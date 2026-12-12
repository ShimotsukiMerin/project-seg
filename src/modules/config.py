import os
from pathlib import Path

ENV_API_BASE_URL = "HU57_4P1_B453_URL"
ENV_USER_AGENT = "HU57_U53R_4G3N7"
ENV_AES_KEY = "HU57_435_K3Y"
ENV_SESSION_ID = "HU57_535510N_1D"
ENV_TOKEN = "HU57_70K3N"
ENV_PROFILE = "HU57_PR0F1L3"

DEFAULT_TIMEOUT = 25


def _candidate_env_paths():
    paths = [Path.cwd() / ".env"]
    # Project root: src/modules/config.py -> ../../..
    project_root = Path(__file__).resolve().parents[2]
    paths.append(project_root / ".env")
    return paths


def find_env_file():
    for path in _candidate_env_paths():
        if path.is_file():
            return path
    return _candidate_env_paths()[-1]


def load_dotenv():
    env_path = None
    for path in _candidate_env_paths():
        if path.is_file():
            env_path = path
            break
    if env_path is None:
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value


def get_api_base_url():
    load_dotenv()
    url = os.getenv(ENV_API_BASE_URL, "").rstrip("/")
    if not url:
        raise SystemExit(1)
    return url


def get_user_agent():
    load_dotenv()
    return os.getenv(ENV_USER_AGENT) or "CustomClient/1.0"


def get_aes_key():
    load_dotenv()
    key = os.getenv(ENV_AES_KEY, "")
    if not key:
        raise ValueError(f"{ENV_AES_KEY} is not set")
    return key.encode("utf-8")


def get_token():
    load_dotenv()
    token = os.getenv(ENV_TOKEN, "")
    if not token:
        raise SystemExit(1)
    return token
