import json
import os
import re
from urllib.parse import urlsplit, urlunsplit, parse_qs


INPUT_FILE = "data/processed/normalized_records.json"
OUTPUT_FILE = "data/processed/deduplicated_records.json"


# ---------------------------------------------------------
# NAME NORMALIZATION
# ---------------------------------------------------------

def normalize_name(name):

    if not name:
        return ""

    name = str(name).lower().strip()

    name = re.sub(
        r"[^a-z0-9\s]",
        " ",
        name
    )

    name = re.sub(
        r"\s+",
        " ",
        name
    )

    return name.strip()


# ---------------------------------------------------------
# URL NORMALIZATION
# ---------------------------------------------------------

def normalize_url(url):

    if not url:
        return ""

    url = str(url).strip()

    try:

        parts = urlsplit(url)

        scheme = parts.scheme.lower()
        domain = parts.netloc.lower()
        path = parts.path.rstrip("/")

        # Keep meaningful query parameters.
        query = parts.query

        # For YouTube, keep the video ID.
        if "youtube.com" in domain:

            params = parse_qs(parts.query)

            video_id = params.get("v", [None])[0]

            if video_id:
                query = f"v={video_id}"

        # For other sites, remove fragments only.
        return urlunsplit(
            (
                scheme,
                domain,
                path,
                query,
                ""
            )
        )

    except Exception:

        return url.lower().rstrip("/")


# ---------------------------------------------------------
# DUPLICATE KEY
# ---------------------------------------------------------

def create_duplicate_key(record):

    entity_type = record.get(
        "entity_type",
        "unknown"
    )

    metadata = record.get(
        "metadata",
        {}
    )

    # -----------------------------------------------------
    # GitHub
    # -----------------------------------------------------

    if entity_type == "repository":

        github_id = metadata.get(
            "github_id"
        )

        if github_id:
            return (
                f"repository|github_id|"
                f"{github_id}"
            )

    # -----------------------------------------------------
    # Hugging Face
    # -----------------------------------------------------

    if entity_type == "model":

        # Hugging Face model URL/name is stable
        url = normalize_url(
            record.get("url")
        )

        if url:
            return (
                f"model|url|{url}"
            )

        name = normalize_name(
            record.get("name")
        )

        return (
            f"model|name|{name}"
        )

    # -----------------------------------------------------
    # YouTube
    # -----------------------------------------------------

    if entity_type == "video":

        youtube_id = metadata.get(
            "youtube_id"
        )

        if youtube_id:
            return (
                f"video|youtube_id|"
                f"{youtube_id}"
            )

        # Fallback to URL
        url = normalize_url(
            record.get("url")
        )

        return (
            f"video|url|{url}"
        )

    # -----------------------------------------------------
    # News
    # -----------------------------------------------------

    if entity_type == "news":

        url = normalize_url(
            record.get("url")
        )

        if url:
            return (
                f"news|url|{url}"
            )

        name = normalize_name(
            record.get("name")
        )

        return (
            f"news|name|{name}"
        )

    # -----------------------------------------------------
    # Official Products
    # -----------------------------------------------------

    if entity_type == "tool":

        url = normalize_url(
            record.get("url")
        )

        if url:
            return (
                f"tool|url|{url}"
            )

        name = normalize_name(
            record.get("name")
        )

        return (
            f"tool|name|{name}"
        )

    # -----------------------------------------------------
    # Generic fallback
    # -----------------------------------------------------

    url = normalize_url(
        record.get("url")
    )

    if url:
        return (
            f"{entity_type}|url|{url}"
        )

    name = normalize_name(
        record.get("name")
    )

    return (
        f"{entity_type}|name|{name}"
    )


# ---------------------------------------------------------
# RECORD QUALITY
# ---------------------------------------------------------

def record_quality(record):

    score = 0

    if record.get("name"):
        score += 2

    if record.get("description"):
        score += 2

    if record.get("url"):
        score += 2

    if record.get("categories"):
        score += 1

    if record.get("source"):
        score += 1

    if record.get("metadata"):
        score += 2

    return score


# ---------------------------------------------------------
# DEDUPLICATION
# ---------------------------------------------------------

def deduplicate_records(records):

    unique_records = {}

    duplicates = 0

    for record in records:

        key = create_duplicate_key(
            record
        )

        if key not in unique_records:

            unique_records[key] = record

        else:

            duplicates += 1

            existing = unique_records[key]

            if (
                record_quality(record)
                >
                record_quality(existing)
            ):

                unique_records[key] = record

    return (
        list(unique_records.values()),
        duplicates
    )


# ---------------------------------------------------------
# LOAD / SAVE
# ---------------------------------------------------------

def load_json(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def save_json(data, path):

    os.makedirs(
        os.path.dirname(path),
        exist_ok=True
    )

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():

    print("=" * 60)
    print("AI ORBIT DEDUPLICATION")
    print("=" * 60)

    records = load_json(
        INPUT_FILE
    )

    print(
        f"Input records: {len(records)}"
    )

    unique_records, duplicates = (
        deduplicate_records(records)
    )

    print(
        f"Duplicates found: {duplicates}"
    )

    print(
        f"Unique records: {len(unique_records)}"
    )

    save_json(
        unique_records,
        OUTPUT_FILE
    )

    print("\n" + "=" * 60)
    print("DEDUPLICATION COMPLETE")
    print("=" * 60)

    print(
        f"Saved: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()