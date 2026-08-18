import json
import os
import re
import feedparser
from bs4 import BeautifulSoup


RSS_FEEDS = {
    "MIT Technology Review": "https://www.technologyreview.com/feed/",
    "TechCrunch": "https://techcrunch.com/feed/",
    "VentureBeat": "https://venturebeat.com/feed/"
}


def clean_html(text):
    """Remove HTML from RSS descriptions."""

    if not text:
        return None

    soup = BeautifulSoup(text, "html.parser")

    clean_text = soup.get_text(
        separator=" ",
        strip=True
    )

    # Remove excessive whitespace
    clean_text = re.sub(
        r"\s+",
        " ",
        clean_text
    ).strip()

    return clean_text if clean_text else None


def collect_feed(source_name, feed_url):
    """Collect articles from one RSS feed."""

    print(f"\nReading: {source_name}")
    print(f"Feed: {feed_url}")

    try:

        feed = feedparser.parse(feed_url)

        if feed.bozo and not feed.entries:
            print("Feed could not be parsed.")
            return []

        print(f"Articles found: {len(feed.entries)}")

        articles = []

        for entry in feed.entries:

            title = entry.get("title")

            if not title:
                continue

            article = {
                "title": title.strip(),

                "description": clean_html(
                    entry.get("summary")
                    or entry.get("description")
                ),

                "url": entry.get("link"),

                "published": (
                    entry.get("published")
                    or entry.get("updated")
                ),

                "author": entry.get("author"),

                "source": source_name
            }

            articles.append(article)

        return articles

    except Exception as error:

        print(
            f"RSS error for {source_name}: {error}"
        )

        return []


def deduplicate_articles(articles):
    """
    Remove duplicate articles using their URL.
    """

    unique_articles = {}
    duplicate_count = 0

    for article in articles:

        url = article.get("url")

        if not url:
            continue

        if url in unique_articles:
            duplicate_count += 1
            continue

        unique_articles[url] = article

    print(f"\nDuplicates removed: {duplicate_count}")

    return list(unique_articles.values())


def save_raw_data(data):

    os.makedirs(
        "data/raw",
        exist_ok=True
    )

    output_path = "data/raw/news_raw.json"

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
        f"\nSaved {len(data)} articles to {output_path}"
    )


if __name__ == "__main__":

    print("=" * 60)
    print("AI NEWS RSS COLLECTION")
    print("=" * 60)

    all_articles = []

    for source_name, feed_url in RSS_FEEDS.items():

        articles = collect_feed(
            source_name,
            feed_url
        )

        all_articles.extend(articles)

    print("\n" + "=" * 60)
    print("DEDUPLICATING NEWS")
    print("=" * 60)

    unique_articles = deduplicate_articles(
        all_articles
    )

    save_raw_data(unique_articles)

    print("\n" + "=" * 60)
    print("NEWS COLLECTION COMPLETE")
    print("=" * 60)
    print(
        f"TOTAL UNIQUE NEWS ARTICLES: "
        f"{len(unique_articles)}"
    )