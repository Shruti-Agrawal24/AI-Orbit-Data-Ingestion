import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_URL = "https://www.googleapis.com/youtube/v3/search"

API_KEY = os.getenv("YOUTUBE_API_KEY")


def search_youtube(query, max_results=30):

    if not API_KEY:
        print("ERROR: YOUTUBE_API_KEY not found in .env")
        return []

    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max_results,
        "order": "relevance",
        "key": API_KEY
    }

    try:

        response = requests.get(
            YOUTUBE_API_URL,
            params=params,
            timeout=(10, 30)
        )

        print(f"HTTP status: {response.status_code}")

        response.raise_for_status()

        return response.json().get("items", [])

    except requests.exceptions.RequestException as error:

        print(f"YouTube API error: {error}")

        return []


def transform_video(video):

    snippet = video.get("snippet", {})
    video_id = video.get("id", {}).get("videoId")

    return {
        "youtube_id": video_id,
        "title": snippet.get("title"),
        "description": snippet.get("description"),
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "published": snippet.get("publishedAt"),
        "channel": snippet.get("channelTitle"),
        "source": "YouTube"
    }


def save_raw_data(data):

    os.makedirs(
        "data/raw",
        exist_ok=True
    )

    output_path = "data/raw/youtube_raw.json"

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

    print(f"\nSaved {len(data)} videos to {output_path}")


if __name__ == "__main__":

    print("=" * 60)
    print("YOUTUBE AI VIDEO COLLECTION")
    print("=" * 60)

    videos = search_youtube(
        query="artificial intelligence AI",
        max_results=30
    )

    transformed = [
        transform_video(video)
        for video in videos
    ]

    save_raw_data(transformed)

    print("\n" + "=" * 60)
    print(f"TOTAL YOUTUBE VIDEOS: {len(transformed)}")
    print("=" * 60)