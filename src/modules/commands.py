import json

from .client import fetch_json
from .config import DEFAULT_TIMEOUT, get_api_base_url
from .decrypt import decrypt_response
from .env import get_credentials
from .parser import (
    extract_class_records,
    extract_staff_rows,
    extract_student_rows,
    format_mark,
    print_record_list,
    row_matches_filter,
)


def _parse_search_args(argv, allow_staff_id=False):
    raw_json = False
    timeout = DEFAULT_TIMEOUT
    filter_keyword = None
    staff_id = None
    positional_args = []
    index = 0

    while index < len(argv):
        arg = argv[index]
        if arg == "--json":
            raw_json = True
        elif arg == "--timeout":
            index += 1
            if index >= len(argv):
                raise SystemExit(1)
            try:
                timeout = int(argv[index])
            except ValueError:
                raise SystemExit(1)
        elif arg.startswith("--timeout="):
            try:
                timeout = int(arg.split("=", 1)[1])
            except ValueError:
                raise SystemExit(1)
        elif allow_staff_id and arg == "--staff-id":
            index += 1
            if index >= len(argv):
                raise SystemExit(1)
            staff_id = argv[index]
        elif allow_staff_id and arg.startswith("--staff-id="):
            staff_id = arg.split("=", 1)[1]
        elif arg in {"--filter", "--contains"}:
            index += 1
            if index >= len(argv):
                raise SystemExit(1)
            filter_keyword = argv[index]
        elif arg.startswith("--filter="):
            filter_keyword = arg.split("=", 1)[1]
        elif arg.startswith("--contains="):
            filter_keyword = arg.split("=", 1)[1]
        elif arg.startswith("-"):
            raise SystemExit(1)
        else:
            positional_args.append(arg)
        index += 1

    return raw_json, timeout, filter_keyword, staff_id, positional_args


def search_student(argv):
    raw_json, timeout, filter_keyword, _, positional_args = _parse_search_args(argv)
    if len(positional_args) != 1:
        raise SystemExit(1)

    session_id, token = get_credentials()
    api_base_url = get_api_base_url()
    data = decrypt_response(
        fetch_json(
            f"{api_base_url}/search/student",
            {"sessionId": session_id, "token": token, "keyword": positional_args[0]},
            timeout,
        )
    )

    if raw_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    rows = extract_student_rows(data)
    if filter_keyword is not None:
        rows = [row for row in rows if row_matches_filter(row, filter_keyword)]
    print_record_list(rows, "No student records found.")


def search_staff(argv):
    raw_json, timeout, filter_keyword, staff_id, positional_args = _parse_search_args(
        argv, allow_staff_id=True
    )

    if staff_id is not None:
        if positional_args:
            raise SystemExit(1)
        endpoint = "/staff/profile"
        params = {"staffId": staff_id}
    else:
        if len(positional_args) != 1:
            raise SystemExit(1)
        endpoint = "/search/staff"
        params = {"keyword": positional_args[0]}

    session_id, token = get_credentials()
    api_base_url = get_api_base_url()
    params.update({"sessionId": session_id, "token": token})
    data = decrypt_response(fetch_json(f"{api_base_url}{endpoint}", params, timeout))

    if raw_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    rows = extract_staff_rows(data)
    if filter_keyword is not None:
        rows = [row for row in rows if row_matches_filter(row, filter_keyword)]
    print_record_list(rows, "No staff records found.")


def get_class_detail(argv):
    raw_json = False
    positional_args = []
    for arg in argv:
        if arg == "--json":
            raw_json = True
        elif arg.startswith("-"):
            raise SystemExit(1)
        else:
            positional_args.append(arg)

    if len(positional_args) != 1:
        raise SystemExit(1)

    session_id, token = get_credentials()
    api_base_url = get_api_base_url()
    data = decrypt_response(
        fetch_json(
            f"{api_base_url}/staff/class/detail",
            {"sessionId": session_id, "token": token, "classId": positional_args[0]},
            DEFAULT_TIMEOUT,
        )
    )

    if raw_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    rows = extract_class_records(data)
    header = rows[0] if rows else data if isinstance(data, dict) else {}
    if isinstance(header, dict):
        for label, value in {
            "Class ID": header.get("classId", ""),
            "Course ID": header.get("courseId", ""),
            "Course Name": header.get("courseName", ""),
            "Class Name": header.get("className", ""),
            "Class Type": header.get("classType", ""),
            "Semester": header.get("semester", ""),
            "Exam Weight": header.get("examWeight", ""),
        }.items():
            formatted = format_mark(value)
            if formatted != "":
                print(f"{label}: {formatted}")
        print()

    sorted_rows = sorted(
        rows,
        key=lambda r: r.get("finalMark") if isinstance(r.get("finalMark"), (int, float)) else float("-inf"),
        reverse=True,
    )
    table = [
        (
            format_mark(row.get("studentId", "")),
            format_mark(row.get("studentName", "")),
            format_mark(row.get("processMark", "")),
            format_mark(row.get("examMark", "")),
            format_mark(row.get("finalMark", "")),
        )
        for row in sorted_rows
    ]

    if not table:
        return

    col_widths = [max(len(row[i]) for row in table) for i in range(5)]
    for row in table:
        print(
            f"{row[0]:<{col_widths[0]}} | "
            f"{row[1]:<{col_widths[1]}} | "
            f"{row[2]:>{col_widths[2]}} | "
            f"{row[3]:>{col_widths[3]}} | "
            f"{row[4]:>{col_widths[4]}}"
        )
