import json


def format_mark(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def extract_class_records(data):
    if isinstance(data, list):
        return [row for row in data if isinstance(row, dict)]
    if isinstance(data, dict):
        rows = data.get("data", [])
        if isinstance(rows, dict):
            rows = rows.get("students", [])
        if isinstance(rows, list):
            return [row for row in rows if isinstance(row, dict)]
    return []


def extract_student_rows(data):
    if isinstance(data, list):
        return [row for row in data if isinstance(row, dict)]
    if isinstance(data, dict):
        rows = data.get("data")
        if isinstance(rows, list):
            return [row for row in rows if isinstance(row, dict)]
        if isinstance(rows, dict) and isinstance(rows.get("students"), list):
            return [row for row in rows["students"] if isinstance(row, dict)]
        if "studentId" in data:
            return [data]
    return []


def extract_staff_rows(data):
    if isinstance(data, list):
        return [row for row in data if isinstance(row, dict)]
    if isinstance(data, dict):
        rows = data.get("data")
        if isinstance(rows, list):
            return [row for row in rows if isinstance(row, dict)]
        if isinstance(rows, dict):
            return [rows]
        if any(key in data for key in ("staffId", "id", "fullName", "name")):
            return [data]
    return []


def row_matches_filter(row, keyword):
    needle = keyword.casefold()
    for value in row.values():
        if isinstance(value, (list, dict)):
            text = json.dumps(value, ensure_ascii=False)
        else:
            text = str(value)
        if needle in text.casefold():
            return True
    return False


def print_record_list(rows, empty_message):
    if not rows:
        print(empty_message)
        return

    for pos, row in enumerate(rows, 1):
        if len(rows) > 1:
            print(f"Result {pos}")
        visible_items = [
            (key, value)
            for key, value in row.items()
            if not (value is None or value == "" or value == -1 or (isinstance(value, (list, dict)) and not value))
        ]
        if visible_items:
            key_width = max(len(str(key)) for key, _ in visible_items)
            for key, value in visible_items:
                text = json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else str(value)
                print(f"{key:<{key_width}} : {text}")
        if pos != len(rows):
            print()
