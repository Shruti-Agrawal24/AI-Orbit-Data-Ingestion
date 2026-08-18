import re
from bs4 import BeautifulSoup
from urllib.parse import urlsplit, urlunsplit


def clean_text(value):
    """Clean HTML and unnecessary whitespace from text."""

    if value is None:
        return None

    if not isinstance(value, str):
        return value

    # Remove HTML
    soup = BeautifulSoup(value, "html.parser")
    text = soup.get_text(" ", strip=True)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text if text else None


def normalize_url(url):
    """Normalize URL formatting."""

    if not url or not isinstance(url, str):
        return None

    url = url.strip()

    if not url:
        return None

    # Add scheme if missing
    if url.startswith("www."):
        url = "https://" + url

    if not url.startswith(("http://", "https://")):
        return url

    try:
        parts = urlsplit(url)

        # Remove fragment
        normalized = urlunsplit((
            parts.scheme.lower(),
            parts.netloc.lower(),
            parts.path.rstrip("/"),
            parts.query,
            ""
        ))

        return normalized

    except Exception:
        return url


def clean_record(record):
    """Clean one raw record."""

    cleaned = dict(record)

    # Clean common text fields
    text_fields = [
        "name",
        "title",
        "description",
        "channel",
        "company"
    ]

    for field in text_fields:
        if field in cleaned:
            cleaned[field] = clean_text(cleaned[field])

    # Normalize URL
    if "url" in cleaned:
        cleaned["url"] = normalize_url(cleaned["url"])

    # Clean source information
    if isinstance(cleaned.get("source"), dict):

        source = dict(cleaned["source"])

        if "name" in source:
            source["name"] = clean_text(source["name"])

        if "url" in source:
            source["url"] = normalize_url(source["url"])

        cleaned["source"] = source

    return cleaned


def clean_records(records):
    """Clean a list of records."""

    cleaned_records = []

    for record in records:

        if not isinstance(record, dict):
            continue

        cleaned = clean_record(record)

        cleaned_records.append(cleaned)

    return cleaned_records