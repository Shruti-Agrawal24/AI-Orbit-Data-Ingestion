import json
import os
from huggingface_hub import HfApi


def collect_models(limit=50):
    """
    Collect popular AI models from Hugging Face.
    """

    api = HfApi()

    models = api.list_models(
        search="AI",
        sort="downloads",
        limit=limit,
        expand=[
            "author",
            "cardData",
            "pipeline_tag",
            "library_name",
            "downloads",
            "likes",
            "lastModified"
        ]
    )

    results = []

    for model in models:

        card_data = model.card_data

        # card_data may be None
        if card_data is not None:
            license_name = getattr(card_data, "license", None)
        else:
            license_name = None

        record = {
            "huggingface_id": model.id,
            "name": model.id.split("/")[-1],
            "author": model.author,
            "description": None,
            "url": f"https://huggingface.co/{model.id}",
            "pipeline_tag": model.pipeline_tag,
            "library_name": model.library_name,
            "downloads": model.downloads,
            "likes": model.likes,
            "last_updated": str(model.last_modified),
            "license": license_name
        }

        results.append(record)

    return results


def save_raw_data(data):

    output_path = "data/raw/huggingface_raw.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )

    print(f"\nSaved {len(data)} records to {output_path}")


if __name__ == "__main__":

    print("=" * 60)
    print("HUGGING FACE AI MODEL COLLECTION")
    print("=" * 60)

    models = collect_models(limit=50)

    save_raw_data(models)

    print("\n" + "=" * 60)
    print(f"TOTAL HUGGING FACE MODELS: {len(models)}")
    print("=" * 60)