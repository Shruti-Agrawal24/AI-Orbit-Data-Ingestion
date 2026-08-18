import json
import os
import time

from huggingface_hub import HfApi, ModelCard


INPUT_FILE = "data/raw/huggingface_raw.json"
OUTPUT_FILE = "data/processed/huggingface_enriched.json"


def load_models():
    """Load models collected during the discovery stage."""

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def clean_description(text):
    """
    Clean the model-card text and create a useful description.

    We only take the beginning of the model card instead of
    storing the entire README.
    """

    if not text:
        return None

    text = text.strip()

    if not text:
        return None

    # Remove excessive blank lines
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    text = " ".join(lines)

    # Keep the description reasonably short
    if len(text) > 500:
        text = text[:500].rsplit(" ", 1)[0] + "..."

    return text


def get_model_description(model_id):
    """
    Fetch the model card for an individual model.
    """

    try:
        card = ModelCard.load(model_id)

        # card.text contains the descriptive text
        description = clean_description(card.text)

        return description

    except Exception as error:
        print(f"Could not fetch description for {model_id}: {error}")
        return None


def enrich_models(models):
    """
    Add model-card descriptions to the raw model records.
    """

    enriched_models = []

    total = len(models)

    print("=" * 60)
    print("HUGGING FACE MODEL ENRICHMENT")
    print("=" * 60)

    for index, model in enumerate(models, start=1):

        model_id = model.get("huggingface_id")

        print(f"[{index}/{total}] {model_id}")

        description = get_model_description(model_id)

        enriched_model = model.copy()

        enriched_model["description"] = description

        enriched_models.append(enriched_model)

        # Small pause to avoid making requests too quickly
        time.sleep(0.2)

    return enriched_models


def save_enriched_data(data):

    os.makedirs(
        os.path.dirname(OUTPUT_FILE),
        exist_ok=True
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\nSaved enriched data to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":

    models = load_models()

    print(f"Models loaded: {len(models)}")

    enriched_models = enrich_models(models)

    save_enriched_data(enriched_models)

    descriptions_found = sum(
        1
        for model in enriched_models
        if model.get("description")
    )

    descriptions_missing = (
        len(enriched_models) - descriptions_found
    )

    print("\n" + "=" * 60)
    print("ENRICHMENT COMPLETE")
    print("=" * 60)
    print(f"Total models: {len(enriched_models)}")
    print(f"Descriptions found: {descriptions_found}")
    print(f"Descriptions missing: {descriptions_missing}")