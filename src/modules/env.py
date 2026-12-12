import os
import subprocess
import sys
from pathlib import Path

from .config import ENV_PROFILE, ENV_SESSION_ID, find_env_file, get_token, load_dotenv


def shell_quote(value):
    return "'" + value.replace("'", "'\\''") + "'"


def get_credentials():
    load_dotenv()
    session_id = os.getenv(ENV_SESSION_ID)
    if not session_id:
        raise SystemExit(1)
    return session_id, get_token()


def _update_dotenv(updates):
    env_path = find_env_file()
    existing_lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.is_file() else []
    remaining = set(updates.keys())
    new_lines = []

    for line in existing_lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in stripped:
            key = stripped.split("=", 1)[0].strip()
            if key in updates:
                new_lines.append(f"{key}={updates[key]}")
                remaining.discard(key)
                continue
        new_lines.append(line)

    for key in updates:
        if key in remaining:
            new_lines.append(f"{key}={updates[key]}")

    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def setup_env(_argv=None):
    print(f"{ENV_SESSION_ID}: ", end="", flush=True)
    session_id = sys.stdin.readline().rstrip("\n")
    if not session_id:
        raise SystemExit(1)

    os.environ[ENV_SESSION_ID] = session_id

    _update_dotenv({ENV_SESSION_ID: session_id})

    if os.name == "nt":
        subprocess.run(
            ["setx", ENV_SESSION_ID, session_id],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        return

    home = Path.home()
    shell_name = Path(os.getenv("SHELL", "")).name
    if os.getenv(ENV_PROFILE):
        profile = Path(os.environ[ENV_PROFILE]).expanduser()
    elif shell_name == "zsh":
        profile = home / ".zshrc"
    elif shell_name == "bash":
        profile = home / ".bashrc"
    else:
        profile = home / ".profile"

    existing_content = profile.read_text() if profile.exists() else ""
    kept_lines = [
        line
        for line in existing_content.splitlines()
        if not line.startswith(f"export {ENV_SESSION_ID}=")
    ]
    kept_lines.append(f"export {ENV_SESSION_ID}={shell_quote(session_id)}")
    profile.write_text("\n".join(kept_lines) + "\n")
