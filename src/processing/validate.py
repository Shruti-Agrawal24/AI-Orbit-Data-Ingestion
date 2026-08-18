import json
import os
from collections import Counter


RECORDS_FILE = "data/processed/deduplicated_records.json"
RELATIONSHIPS_FILE = "data/processed/relationships.json"


VALID_ENTITY_TYPES = {
    "repository",
    "model",
    "news",
    "video",
    "tool"
}

VALID_RELATIONS = {
    "mentions",
    "references"
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def main():

    print("=" * 60)
    print("AI ORBIT DATA VALIDATION")
    print("=" * 60)

    records = load_json(RECORDS_FILE)
    relationships = load_json(RELATIONSHIPS_FILE)

    print(f"Records loaded: {len(records)}")
    print(f"Relationships loaded: {len(relationships)}")

    errors = []
    warnings = []

    # -----------------------------------------------------
    # RECORD VALIDATION
    # -----------------------------------------------------

    required_fields = {
        "id",
        "entity_type",
        "name",
        "url",
        "source"
    }

    record_ids = set()

    for index, record in enumerate(records):

        # Required fields
        missing = [
            field
            for field in required_fields
            if not record.get(field)
        ]

        if missing:
            errors.append(
                f"Record {index}: missing {missing}"
            )

        # Entity type
        entity_type = record.get("entity_type")

        if entity_type not in VALID_ENTITY_TYPES:
            errors.append(
                f"Record {index}: invalid entity_type "
                f"'{entity_type}'"
            )

        # Duplicate IDs
        record_id = record.get("id")

        if record_id in record_ids:
            errors.append(
                f"Record {index}: duplicate ID "
                f"'{record_id}'"
            )

        record_ids.add(record_id)

    # -----------------------------------------------------
    # ENTITY TYPE DISTRIBUTION
    # -----------------------------------------------------

    type_counts = Counter(
        record.get("entity_type")
        for record in records
    )

    print("\nENTITY TYPE DISTRIBUTION")
    print("-" * 40)

    for entity_type, count in sorted(
        type_counts.items()
    ):
        print(
            f"{entity_type}: {count}"
        )

    # -----------------------------------------------------
    # RELATIONSHIP VALIDATION
    # -----------------------------------------------------

    relationship_keys = set()

    for index, relationship in enumerate(
        relationships
    ):

        required_relationship_fields = {
            "source_id",
            "source_type",
            "relation",
            "target_id",
            "target_type"
        }

        missing = [
            field
            for field in required_relationship_fields
            if not relationship.get(field)
        ]

        if missing:
            errors.append(
                f"Relationship {index}: "
                f"missing {missing}"
            )
            continue

        source_id = relationship[
            "source_id"
        ]

        target_id = relationship[
            "target_id"
        ]

        source_type = relationship[
            "source_type"
        ]

        target_type = relationship[
            "target_type"
        ]

        relation = relationship[
            "relation"
        ]

        # Source ID exists
        if source_id not in record_ids:
            errors.append(
                f"Relationship {index}: "
                f"source ID not found: {source_id}"
            )

        # Target ID exists
        if target_id not in record_ids:
            errors.append(
                f"Relationship {index}: "
                f"target ID not found: {target_id}"
            )

        # Valid entity types
        if source_type not in VALID_ENTITY_TYPES:
            errors.append(
                f"Relationship {index}: "
                f"invalid source type: {source_type}"
            )

        if target_type not in VALID_ENTITY_TYPES:
            errors.append(
                f"Relationship {index}: "
                f"invalid target type: {target_type}"
            )

        # Valid relationship
        if relation not in VALID_RELATIONS:
            errors.append(
                f"Relationship {index}: "
                f"invalid relation: {relation}"
            )

        # Self relationship
        if source_id == target_id:
            errors.append(
                f"Relationship {index}: "
                f"self relationship detected"
            )

        # Duplicate relationship
        key = (
            source_id,
            relation,
            target_id
        )

        if key in relationship_keys:
            errors.append(
                f"Relationship {index}: "
                f"duplicate relationship"
            )

        relationship_keys.add(key)

    # -----------------------------------------------------
    # RELATIONSHIP DISTRIBUTION
    # -----------------------------------------------------

    relation_counts = Counter(
        relationship.get("relation")
        for relationship in relationships
    )

    print("\nRELATIONSHIP DISTRIBUTION")
    print("-" * 40)

    for relation, count in sorted(
        relation_counts.items()
    ):
        print(
            f"{relation}: {count}"
        )

    # -----------------------------------------------------
    # FINAL RESULT
    # -----------------------------------------------------

    print("\n" + "=" * 60)
    print("VALIDATION RESULT")
    print("=" * 60)

    print(
        f"Total records: {len(records)}"
    )

    print(
        f"Total relationships: "
        f"{len(relationships)}"
    )

    print(
        f"Errors: {len(errors)}"
    )

    print(
        f"Warnings: {len(warnings)}"
    )

    if errors:

        print("\nVALIDATION ERRORS")
        print("-" * 40)

        for error in errors:
            print(f"- {error}")

        print("\n❌ VALIDATION FAILED")

    else:

        print("\n✅ VALIDATION PASSED")

    if warnings:

        print("\nWARNINGS")
        print("-" * 40)

        for warning in warnings:
            print(f"- {warning}")


if __name__ == "__main__":
    main()