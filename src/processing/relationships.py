import json
import os
import re


INPUT_FILE = "data/processed/deduplicated_records.json"
OUTPUT_FILE = "data/processed/relationships.json"


# ---------------------------------------------------------
# LOAD / SAVE
# ---------------------------------------------------------

def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )


# ---------------------------------------------------------
# TEXT HELPERS
# ---------------------------------------------------------

def normalize_text(value):
    """Normalize text for matching."""

    if not value:
        return ""

    value = str(value).lower()

    value = re.sub(
        r"[^a-z0-9\s]",
        " ",
        value
    )

    value = re.sub(
        r"\s+",
        " ",
        value
    )

    return value.strip()


def build_search_text(record):
    """Combine useful fields for evidence-based matching."""

    parts = [
        record.get("name"),
        record.get("description")
    ]

    categories = record.get("categories", [])

    if isinstance(categories, list):
        parts.extend(categories)

    metadata = record.get("metadata", {})

    if isinstance(metadata, dict):
        for value in metadata.values():

            if isinstance(value, str):
                parts.append(value)

    return normalize_text(
        " ".join(
            str(x)
            for x in parts
            if x
        )
    )


# ---------------------------------------------------------
# RELATIONSHIP HELPERS
# ---------------------------------------------------------

def create_relationship(
    source_id,
    source_type,
    target_id,
    target_type,
    relation,
    evidence
):
    return {
        "source_id": source_id,
        "source_type": source_type,
        "relation": relation,
        "target_id": target_id,
        "target_type": target_type,
        "evidence": evidence
    }


# ---------------------------------------------------------
# BUILD ENTITY INDEX
# ---------------------------------------------------------

def build_entity_index(records):

    index = []

    for record in records:

        name = record.get("name")

        if not name:
            continue

        normalized_name = normalize_text(
            name
        )

        # Ignore extremely short names
        if len(normalized_name) < 3:
            continue

        index.append({
            "record": record,
            "name": normalized_name,
            "words": set(
                normalized_name.split()
            )
        })

    return index


# ---------------------------------------------------------
# FIND RELATIONSHIPS
# ---------------------------------------------------------

def find_relationships(records):

    relationships = []

    entity_index = build_entity_index(
        records
    )

    # -----------------------------------------------------
    # Only use meaningful cross-entity relationships
    # -----------------------------------------------------

    for source in records:

        source_id = source.get("id")

        source_type = source.get(
            "entity_type"
        )

        source_text = build_search_text(
            source
        )

        if not source_id or not source_text:
            continue

        for target_info in entity_index:

            target = target_info["record"]

            target_id = target.get("id")

            target_type = target.get(
                "entity_type"
            )

            # Same record
            if source_id == target_id:
                continue

            # Same entity type is not useful
            # for our cross-entity graph
            if source_type == target_type:
                continue

            target_name = target_info["name"]

            # Avoid matching tiny/common names
            if len(target_name) < 5:
                continue

            # -------------------------------------------------
            # Exact phrase evidence
            # -------------------------------------------------

            if target_name not in source_text:
                continue

            relation = None

            # -------------------------------------------------
            # News mentions an entity
            # -------------------------------------------------

            if source_type == "news":

                if target_type in [
                    "tool",
                    "model",
                    "repository"
                ]:

                    relation = "mentions"

            # -------------------------------------------------
            # YouTube video mentions an entity
            # -------------------------------------------------

            elif source_type == "video":

                if target_type in [
                    "tool",
                    "model",
                    "repository"
                ]:

                    relation = "mentions"

            # -------------------------------------------------
            # Repository references a model/tool
            # -------------------------------------------------

            elif source_type == "repository":

                if target_type in [
                    "model",
                    "tool"
                ]:

                    relation = "references"

            # -------------------------------------------------
            # Model references a tool/repository
            # -------------------------------------------------

            elif source_type == "model":

                if target_type in [
                    "tool",
                    "repository"
                ]:

                    relation = "references"

            # -------------------------------------------------
            # Product references a model/repository
            # -------------------------------------------------

            elif source_type == "tool":

                if target_type in [
                    "model",
                    "repository"
                ]:

                    relation = "references"

            if relation:

                relationships.append(
                    create_relationship(
                        source_id=source_id,
                        source_type=source_type,
                        target_id=target_id,
                        target_type=target_type,
                        relation=relation,
                        evidence=(
                            f"Target entity name "
                            f"'{target.get('name')}' "
                            f"was found in the source "
                            f"record's text."
                        )
                    )
                )
    return relationships


# ---------------------------------------------------------
# REMOVE DUPLICATE RELATIONSHIPS
# ---------------------------------------------------------

def deduplicate_relationships(
    relationships
):

    unique = {}

    for relationship in relationships:

        key = (
            relationship["source_id"],
            relationship["relation"],
            relationship["target_id"]
        )

        if key not in unique:
            unique[key] = relationship

    return list(
        unique.values()
    )


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():

    print("=" * 60)
    print("AI ORBIT RELATIONSHIP MAPPING")
    print("=" * 60)

    records = load_json(
        INPUT_FILE
    )

    print(
        f"Input entities: {len(records)}"
    )

    relationships = find_relationships(
        records
    )

    relationships = deduplicate_relationships(
        relationships
    )

    print(
        f"Relationships found: "
        f"{len(relationships)}"
    )

    # -----------------------------------------------------
    # Relationship distribution
    # -----------------------------------------------------

    relation_counts = {}

    for relationship in relationships:

        relation = relationship[
            "relation"
        ]

        relation_counts[relation] = (
            relation_counts.get(
                relation,
                0
            ) + 1
        )

    print("\nRELATIONSHIP DISTRIBUTION")
    print("-" * 40)

    for relation, count in sorted(
        relation_counts.items()
    ):

        print(
            f"{relation}: {count}"
        )

    save_json(
        relationships,
        OUTPUT_FILE
    )

    print("\n" + "=" * 60)
    print("RELATIONSHIP MAPPING COMPLETE")
    print("=" * 60)

    print(
        f"Saved: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()