import json
import re
from urllib.parse import urlsplit, urlunsplit


INPUT_FILE = "data/processed/normalized_records.json"


def normalize_name(name):
    if not name:
        return ""

    name = str(name).lower().strip()
    name = re.sub(r"[^a-z0-9\s]", " ", name)
    name = re.sub(r"\s+", " ", name)

    return name.strip()


def normalize_url(url):
    if not url:
        return ""

    try:
        parts = urlsplit(str(url).strip())

        return urlunsplit(
            (
                parts.scheme.lower(),
                parts.netloc.lower(),
                parts.path.rstrip("/"),
                "",
                ""
            )
        )

    except Exception:
        return str(url).lower().rstrip("/")


def duplicate_key(record):

    entity_type = record.get(
        "entity_type",
        "unknown"
    )

    url = normalize_url(
        record.get("url")
    )

    name = normalize_name(
        record.get("name")
    )

    if url:
        return f"{entity_type}|url|{url}"

    return f"{entity_type}|name|{name}"


def main():

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        records = json.load(file)

    groups = {}

    for record in records:

        key = duplicate_key(record)

        if key not in groups:
            groups[key] = []

        groups[key].append(record)

    duplicate_groups = [
        group
        for group in groups.values()
        if len(group) > 1
    ]

    print("=" * 60)
    print("DUPLICATE VERIFICATION")
    print("=" * 60)

    print(
        f"Total normalized records: {len(records)}"
    )

    print(
        f"Duplicate groups: {len(duplicate_groups)}"
    )

    total_duplicate_records = sum(
        len(group) - 1
        for group in duplicate_groups
    )

    print(
        f"Records marked as duplicates: "
        f"{total_duplicate_records}"
    )

    print("\n" + "=" * 60)
    print("DUPLICATE GROUPS")
    print("=" * 60)

    for number, group in enumerate(
        duplicate_groups,
        start=1
    ):

        print(f"\n--- Duplicate Group {number} ---")

        for record in group:

            print(
                f"Type: {record.get('entity_type')}"
            )

            print(
                f"Name: {record.get('name')}"
            )

            print(
                f"URL: {record.get('url')}"
            )

            print(
                f"ID: {record.get('id')}"
            )

            print()


if __name__ == "__main__":
    main()