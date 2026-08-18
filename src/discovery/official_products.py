import json
import os
import requests
from bs4 import BeautifulSoup


PRODUCTS = [
    {
        "name": "ChatGPT",
        "url": "https://chatgpt.com/",
        "company": "OpenAI",
        "category": "Personal AI Assistant"
    },
    {
        "name": "Claude",
        "url": "https://claude.ai/",
        "company": "Anthropic",
        "category": "Personal AI Assistant"
    },
    {
        "name": "Gemini",
        "url": "https://gemini.google.com/",
        "company": "Google",
        "category": "Personal AI Assistant"
    },
    {
        "name": "Perplexity",
        "url": "https://www.perplexity.ai/",
        "company": "Perplexity",
        "category": "AI Search"
    },
    {
        "name": "Microsoft Copilot",
        "url": "https://copilot.microsoft.com/",
        "company": "Microsoft",
        "category": "Personal AI Assistant"
    },
    {
        "name": "Midjourney",
        "url": "https://www.midjourney.com/",
        "company": "Midjourney",
        "category": "Creative AI"
    },
    {
        "name": "Runway",
        "url": "https://runwayml.com/",
        "company": "Runway",
        "category": "Creative AI"
    },
    {
        "name": "ElevenLabs",
        "url": "https://elevenlabs.io/",
        "company": "ElevenLabs",
        "category": "AI Audio"
    },
    {
        "name": "Cursor",
        "url": "https://www.cursor.com/",
        "company": "Anysphere",
        "category": "AI Coding Tool"
    },
    {
        "name": "GitHub Copilot",
        "url": "https://github.com/features/copilot",
        "company": "GitHub",
        "category": "AI Coding Tool"
    },
    {
        "name": "Hugging Face",
        "url": "https://huggingface.co/",
        "company": "Hugging Face",
        "category": "AI Platform"
    },
    {
        "name": "Replicate",
        "url": "https://replicate.com/",
        "company": "Replicate",
        "category": "AI Platform"
    },
    {
        "name": "Cohere",
        "url": "https://cohere.com/",
        "company": "Cohere",
        "category": "AI Platform"
    },
    {
        "name": "Mistral AI",
        "url": "https://mistral.ai/",
        "company": "Mistral AI",
        "category": "AI Platform"
    },
    {
        "name": "Notion AI",
        "url": "https://www.notion.com/product/ai",
        "company": "Notion",
        "category": "Productivity AI"
    },
    {
        "name": "Canva AI",
        "url": "https://www.canva.com/ai-image-generator/",
        "company": "Canva",
        "category": "Creative AI"
    },
    {
        "name": "Descript",
        "url": "https://www.descript.com/",
        "company": "Descript",
        "category": "AI Media Tool"
    },
    {
        "name": "Gamma",
        "url": "https://gamma.app/",
        "company": "Gamma",
        "category": "AI Presentation Tool"
    }
]


def fetch_product_page(product):
    """Fetch and extract basic information from an official product page."""

    try:
        response = requests.get(
            product["url"],
            headers={
                "User-Agent": "Mozilla/5.0"
            },
            timeout=(10, 30)
        )

        print(
            f"{product['name']}: HTTP {response.status_code}"
        )

        if response.status_code != 200:
            return None

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Try meta description first
        description_tag = soup.find(
            "meta",
            attrs={"name": "description"}
        )

        description = None

        if description_tag:
            description = description_tag.get("content")

        # Fallback to Open Graph description
        if not description:

            og_description = soup.find(
                "meta",
                attrs={"property": "og:description"}
            )

            if og_description:
                description = og_description.get("content")

        return {
            "name": product["name"],
            "description": description,
            "url": product["url"],
            "company": product["company"],
            "category": product["category"],
            "source": {
                "name": product["company"],
                "url": product["url"]
            }
        }

    except requests.exceptions.RequestException as error:

        print(
            f"{product['name']}: request failed - {error}"
        )

        return None

    except Exception as error:

        print(
            f"{product['name']}: extraction failed - {error}"
        )

        return None


def save_data(data):

    os.makedirs(
        "data/raw",
        exist_ok=True
    )

    output_path = (
        "data/raw/official_products_raw.json"
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )

    print(
        f"\nSaved {len(data)} products to "
        f"{output_path}"
    )


if __name__ == "__main__":

    print("=" * 60)
    print("OFFICIAL AI PRODUCT COLLECTION")
    print("=" * 60)

    products = []

    for product in PRODUCTS:

        result = fetch_product_page(product)

        if result:
            products.append(result)

    save_data(products)

    print("\n" + "=" * 60)
    print("OFFICIAL PRODUCT COLLECTION COMPLETE")
    print("=" * 60)
    print(
        f"TOTAL PRODUCTS: {len(products)}"
    )