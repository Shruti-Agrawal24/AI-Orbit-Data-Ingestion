import json
import os

from cleaning import clean_records


# ---------------------------------------------------------
# FILE PATHS
# ---------------------------------------------------------

RAW_FILES = [
    "data/raw/github_raw.json",
    "data/raw/huggingface_raw.json",
    "data/raw/news_raw.json",
    "data/raw/youtube_raw.json",
    "data/raw/official_products_raw.json",
]

# Use enriched Hugging Face data if available
HUGGINGFACE_ENRICHED = "data/processed/huggingface_enriched.json"

OUTPUT_FILE = "data/processed/cleaned_records.json"


# ---------------------------------------------------------
# LOAD JSON
# ---------------------------------------------------------

def load_json(path):
    """Load a JSON file."""

    if not os.path.exists(path):
        print(f"WARNING: File not found: {path}")
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list):
            return data

        print(f"WARNING: Expected a list in {path}")
        return []

    except json.JSONDecodeError as error:
        print(f"ERROR: Invalid JSON in {path}")
        print(error)
        return []


# ---------------------------------------------------------
# COLLECT ALL RECORDS
# ---------------------------------------------------------

def collect_all_records():

    all_records = []

    print("=" * 60)
    print("LOADING RAW DATA")
    print("=" * 60)

    for path in RAW_FILES:

        records = load_json(path)

        print(f"{path}: {len(records)} records")

        all_records.extend(records)

    # -----------------------------------------------------
    # Replace raw Hugging Face records with enriched ones
    # -----------------------------------------------------

    if os.path.exists(HUGGINGFACE_ENRICHED):

        enriched = load_json(HUGGINGFACE_ENRICHED)

        print(
            f"{HUGGINGFACE_ENRICHED}: "
            f"{len(enriched)} records"
        )

        # Remove raw Hugging Face records
        # because enriched records are better versions.
        raw_hf = load_json("data/raw/huggingface_raw.json")

        all_records = [
            record
            for record in all_records
            if record not in raw_hf
        ]

        all_records.extend(enriched)

    return all_records


# ---------------------------------------------------------
# SAVE JSON
# ---------------------------------------------------------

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
# MAIN PIPELINE
# ---------------------------------------------------------

def main():

    print("\n" + "=" * 60)
    print("AI ORBIT DATA PREPARATION")
    print("=" * 60)

    # 1. Load
    records = collect_all_records()

    print("\n" + "=" * 60)
    print("COMBINED DATA")
    print("=" * 60)

    print(
        f"Total records loaded: {len(records)}"
    )

    # 2. Clean
    print("\n" + "=" * 60)
    print("CLEANING DATA")
    print("=" * 60)

    cleaned_records = clean_records(records)

    print(
        f"Records after cleaning: "
        f"{len(cleaned_records)}"
    )

    # 3. Save
    save_json(
        cleaned_records,
        OUTPUT_FILE
    )

    print("\n" + "=" * 60)
    print("CLEANING COMPLETE")
    print("=" * 60)

    print(
        f"Saved: {OUTPUT_FILE}"
    )

    print(
        f"Final cleaned records: "
        f"{len(cleaned_records)}"
    )


if __name__ == "__main__":
    main()