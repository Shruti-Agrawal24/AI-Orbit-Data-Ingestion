import json
import os
import uuid


INPUT_FILE = "data/processed/cleaned_records.json"
OUTPUT_FILE = "data/processed/normalized_records.json"


def get_first(record, fields, default=None):
    for field in fields:
        value = record.get(field)

        if value is not None and value != "":
            return value

    return default


def detect_source(record):
    """Detect source from the actual record structure."""

    # GitHub
    if "github_id" in record:
        return "GitHub"

    # Hugging Face
    if "huggingface_id" in record:
        return "Hugging Face"

    # YouTube
    if "youtube_id" in record:
        return "YouTube"

    # News / RSS
    if (
        "published" in record
        or "published_at" in record
        or "author" in record
    ):
        return "News"

    # Official Products
    if (
        "company" in record
        or "product_category" in record
    ):
        return "Official Product"

    return "Unknown"


def detect_entity_type(record, source):

    if source == "GitHub":
        return "repository"

    if source == "Hugging Face":
        return "model"

    if source == "YouTube":
        return "video"

    if source == "News":
        return "news"

    if source == "Official Product":
        return "tool"

    return "other"


def normalize_categories(record):

    categories = []

    # Existing category
    category = record.get("category")

    if category:
        if isinstance(category, list):
            categories.extend(category)
        else:
            categories.append(str(category))

    # GitHub topics
    topics = record.get("topics")

    if isinstance(topics, list):
        categories.extend(
            str(topic)
            for topic in topics
            if topic
        )

    # Hugging Face task
    pipeline_tag = record.get("pipeline_tag")

    if pipeline_tag:
        categories.append(
            str(pipeline_tag)
        )

    # Remove duplicates
    categories = list(
        dict.fromkeys(categories)
    )

    return categories


def normalize_record(record):

    source = detect_source(record)

    entity_type = detect_entity_type(
        record,
        source
    )

    name = get_first(
        record,
        [
            "name",
            "title",
            "model_name",
            "model_id",
            "full_name"
        ],
        "Unnamed Entity"
    )

    description = get_first(
        record,
        [
            "description",
            "summary",
            "about"
        ]
    )

    url = get_first(
        record,
        [
            "url",
            "html_url",
            "webpage_url",
            "link"
        ]
    )

    normalized = {
        "id": str(uuid.uuid4()),

        "entity_type": entity_type,

        "name": str(name).strip(),

        "description": description,

        "url": url,

        "categories": normalize_categories(record),

        "source": {
            "name": source,
            "url": None
        }
    }

    # -----------------------------------------------------
    # Preserve specialized metadata
    # -----------------------------------------------------

    metadata = {}

    # GitHub
    if source == "GitHub":

        fields = {
            "github_id": "github_id",
            "full_name": "full_name",
            "stars": "stars",
            "primary_language": "primary_language",
            "last_updated": "last_updated",
            "owner": "owner",
            "fork": "fork"
        }

        for output_name, input_name in fields.items():

            if input_name in record:
                metadata[output_name] = record[input_name]

    # Hugging Face
    elif source == "Hugging Face":

        fields = {
            "license": "license",
            "author": "author",
            "pipeline_tag": "pipeline_tag",
            "downloads": "downloads",
            "likes": "likes",
            "last_modified": "lastModified",
            "library": "library_name"
        }

        for output_name, input_name in fields.items():

            if input_name in record:
                metadata[output_name] = record[input_name]

    # YouTube
    elif source == "YouTube":

        fields = {
            "youtube_id": "youtube_id",
            "channel": "channel",
            "published": "published"
        }

        for output_name, input_name in fields.items():

            if input_name in record:
                metadata[output_name] = record[input_name]

    # News
    elif source == "News":

        fields = {
            "published": "published",
            "author": "author"
        }

        for output_name, input_name in fields.items():

            if input_name in record:
                metadata[output_name] = record[input_name]

    # Official products
    elif source == "Official Product":

        fields = {
            "company": "company",
            "product_category": "product_category",
            "category": "category"
        }

        for output_name, input_name in fields.items():

            if input_name in record:
                metadata[output_name] = record[input_name]

    if metadata:
        normalized["metadata"] = metadata

    return normalized


def normalize_records(records):

    normalized = []

    for record in records:

        if not isinstance(record, dict):
            continue

        try:
            normalized.append(
                normalize_record(record)
            )

        except Exception as error:

            print(
                "WARNING: Could not normalize record:",
                error
            )

    return normalized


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


def main():

    print("=" * 60)
    print("AI ORBIT NORMALIZATION")
    print("=" * 60)

    records = load_json(INPUT_FILE)

    print(
        f"Input records: {len(records)}"
    )

    normalized = normalize_records(records)

    print(
        f"Normalized records: {len(normalized)}"
    )

    # Distribution
    type_counts = {}

    for record in normalized:

        entity_type = record["entity_type"]

        type_counts[entity_type] = (
            type_counts.get(
                entity_type,
                0
            ) + 1
        )

    print("\nENTITY TYPE DISTRIBUTION")
    print("-" * 40)

    for entity_type, count in sorted(
        type_counts.items()
    ):

        print(
            f"{entity_type}: {count}"
        )

    save_json(
        normalized,
        OUTPUT_FILE
    )

    print("\n" + "=" * 60)
    print("NORMALIZATION COMPLETE")
    print("=" * 60)

    print(
        f"Saved: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()