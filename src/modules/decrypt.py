import base64
import hmac
import json
from functools import lru_cache

from .config import get_aes_key


def gf_mul(a, b):
    result = 0
    for _ in range(8):
        if b & 1:
            result ^= a
        high_bit = a & 0x80
        a = (a << 1) & 0xFF
        if high_bit:
            a ^= 0x1B
        b >>= 1
    return result


def gf_pow(base, exp):
    result = 1
    while exp:
        if exp & 1:
            result = gf_mul(result, base)
        base = gf_mul(base, base)
        exp >>= 1
    return result


def rotl8(value, shift):
    return ((value << shift) | (value >> (8 - shift))) & 0xFF


def build_sbox():
    sbox = []
    for byte_val in range(256):
        inv = 0 if byte_val == 0 else gf_pow(byte_val, 254)
        sbox.append(
            inv ^ rotl8(inv, 1) ^ rotl8(inv, 2) ^ rotl8(inv, 3) ^ rotl8(inv, 4) ^ 0x63
        )
    return sbox


SBOX = build_sbox()


def xtime(byte_val):
    byte_val <<= 1
    if byte_val & 0x100:
        byte_val ^= 0x11B
    return byte_val & 0xFF


def mix_columns(state):
    for col in range(4):
        offset = col * 4
        column = state[offset:offset + 4]
        xor_all = column[0] ^ column[1] ^ column[2] ^ column[3]
        first_byte = column[0]
        state[offset + 0] ^= xor_all ^ xtime(column[0] ^ column[1])
        state[offset + 1] ^= xor_all ^ xtime(column[1] ^ column[2])
        state[offset + 2] ^= xor_all ^ xtime(column[2] ^ column[3])
        state[offset + 3] ^= xor_all ^ xtime(column[3] ^ first_byte)


def shift_rows(state):
    state[1], state[5], state[9], state[13] = state[5], state[9], state[13], state[1]
    state[2], state[6], state[10], state[14] = state[10], state[14], state[2], state[6]
    state[3], state[7], state[11], state[15] = state[15], state[3], state[7], state[11]


def add_round_key(state, round_key):
    for i in range(16):
        state[i] ^= round_key[i]


@lru_cache(maxsize=4)
def expand_key(key):
    if len(key) != 16:
        raise ValueError("AES-128 key must be 16 bytes")

    expanded = bytearray(key)
    rcon = 1
    while len(expanded) < 176:
        temp = list(expanded[-4:])
        if len(expanded) % 16 == 0:
            temp = temp[1:] + temp[:1]
            temp = [SBOX[b] for b in temp]
            temp[0] ^= rcon
            rcon = gf_mul(rcon, 2)
        for b in temp:
            expanded.append(expanded[-16] ^ b)
    return bytes(expanded)


def aes_encrypt_block(block, round_keys):
    if len(block) != 16:
        raise ValueError("AES block must be 16 bytes")

    state = bytearray(block)
    add_round_key(state, round_keys[:16])

    for round_num in range(1, 10):
        for i, byte_val in enumerate(state):
            state[i] = SBOX[byte_val]
        shift_rows(state)
        mix_columns(state)
        add_round_key(state, round_keys[round_num * 16:(round_num + 1) * 16])

    for i, byte_val in enumerate(state):
        state[i] = SBOX[byte_val]
    shift_rows(state)
    add_round_key(state, round_keys[160:176])
    return bytes(state)


def xor_bytes(left, right):
    return bytes(a ^ b for a, b in zip(left, right))


def inc32(counter_block):
    prefix = int.from_bytes(counter_block[:12], "big")
    counter = (int.from_bytes(counter_block[12:], "big") + 1) & 0xFFFFFFFF
    return prefix.to_bytes(12, "big") + counter.to_bytes(4, "big")


def aes_ctr_crypt(counter_block, data, round_keys):
    output = bytearray()
    for offset in range(0, len(data), 16):
        chunk = data[offset:offset + 16]
        output.extend(xor_bytes(chunk, aes_encrypt_block(counter_block, round_keys)[:len(chunk)]))
        counter_block = inc32(counter_block)
    return bytes(output)


def ghash_mul(x, y):
    reduction_poly = 0xE1000000000000000000000000000000
    result = 0
    v = y
    for i in range(128):
        if (x >> (127 - i)) & 1:
            result ^= v
        v = (v >> 1) ^ reduction_poly if v & 1 else v >> 1
    return result


def pad16(data):
    return data if len(data) % 16 == 0 else data + b"\x00" * (16 - len(data) % 16)


def ghash(hash_subkey, aad, ciphertext):
    accumulator = 0
    h = int.from_bytes(hash_subkey, "big")
    padded = pad16(aad) + pad16(ciphertext)
    padded += (len(aad) * 8).to_bytes(8, "big") + (len(ciphertext) * 8).to_bytes(8, "big")
    for offset in range(0, len(padded), 16):
        block_int = int.from_bytes(padded[offset:offset + 16], "big")
        accumulator = ghash_mul(accumulator ^ block_int, h)
    return accumulator.to_bytes(16, "big")


def aes_gcm_decrypt(nonce, ciphertext, tag, aad=b"", key=None):
    if len(nonce) != 12:
        raise ValueError("expected 12-byte AES-GCM nonce")

    round_keys = expand_key(get_aes_key() if key is None else key)
    j0 = nonce + b"\x00\x00\x00\x01"
    hash_subkey = aes_encrypt_block(b"\x00" * 16, round_keys)
    expected_tag = xor_bytes(
        aes_encrypt_block(j0, round_keys),
        ghash(hash_subkey, aad, ciphertext),
    )
    if not hmac.compare_digest(expected_tag, tag):
        raise ValueError("AES-GCM authentication tag mismatch")
    return aes_ctr_crypt(inc32(j0), ciphertext, round_keys)


def decrypt_payload(encoded_data):
    raw_bytes = base64.b64decode(encoded_data)
    if len(raw_bytes) < 29:
        raise ValueError("encrypted response is too short")

    nonce = raw_bytes[:12]
    ciphertext = raw_bytes[12:-16]
    tag = raw_bytes[-16:]
    plaintext = aes_gcm_decrypt(nonce, ciphertext, tag)
    return json.loads(plaintext.decode("utf-8"))


def decrypt_response(response_data):
    if (
        isinstance(response_data, dict)
        and response_data.get("encript") is True
        and isinstance(response_data.get("data"), str)
    ):
        return decrypt_payload(response_data["data"])
    return response_data
