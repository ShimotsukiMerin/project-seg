#!/usr/bin/python3
import sys
from urllib.error import HTTPError, URLError

from modules import get_class_detail, search_staff, search_student, setup_env


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        raise SystemExit(1)
    command, rest = args[0], args[1:]

    try:
        if command in {"s", "student", "search"}:
            search_student(rest)
        elif command in {"st", "staff"}:
            search_staff(rest)
        elif command in {"c", "class"}:
            get_class_detail(rest)
        elif command in {"e", "env", "setup", "setenv"}:
            setup_env(rest)
        else:
            raise SystemExit(1)
    except (HTTPError, URLError, TimeoutError, OSError):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
