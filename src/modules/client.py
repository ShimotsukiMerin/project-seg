import json
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .config import DEFAULT_TIMEOUT, get_user_agent


def fetch_json(url, params, timeout=DEFAULT_TIMEOUT):
    full_url = f"{url}?{urlencode(params)}"
    request = Request(
        full_url,
        headers={"Accept": "application/json", "User-Agent": get_user_agent()},
        method="GET",
    )
    with urlopen(request, timeout=timeout) as response:
        print(f"{response.status} GET {url}", file=sys.stderr)
        return json.loads(response.read().decode("utf-8"))
