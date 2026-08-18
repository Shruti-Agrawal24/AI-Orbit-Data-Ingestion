import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_API_URL = "https://api.github.com/search/repositories"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

token = os.getenv("GITHUB_TOKEN")

if token:
    HEADERS["Authorization"] = f"Bearer {token}"


def search_github_repositories(query, per_page=30):
    """Search GitHub repositories using the REST API."""

    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": per_page
    }

    try:
        response = requests.get(
            GITHUB_API_URL,
            headers=HEADERS,
            params=params,
            timeout=(10, 30)
        )

        print(f"HTTP status: {response.status_code}")

        response.raise_for_status()

        return response.json().get("items", [])

    except requests.exceptions.Timeout:
        print(f"Timeout while searching GitHub: {query}")
        return []

    except requests.exceptions.RequestException as error:
        print(f"GitHub API error for '{query}': {error}")
        return []


def transform_repository(repo):
    """Convert GitHub response into our repository structure."""

    return {
        "github_id": repo.get("id"),
        "name": repo.get("name"),
        "full_name": repo.get("full_name"),
        "description": repo.get("description"),
        "url": repo.get("html_url"),
        "stars": repo.get("stargazers_count"),
        "primary_language": repo.get("language"),
        "last_updated": repo.get("updated_at"),
        "topics": repo.get("topics", []),
        "owner": repo.get("owner", {}).get("login"),
        "fork": repo.get("fork", False)
    }


def save_raw_data(data):
    output_path = "data/raw/github_raw.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(data)} records to {output_path}")


if __name__ == "__main__":

    queries = [
        "topic:artificial-intelligence",
        "topic:machine-learning",
        "topic:llm",
        "topic:ai-agents",
        "topic:mcp-server"
    ]

    all_repositories = {}

    print("=" * 60)
    print("GITHUB AI ECOSYSTEM COLLECTION")
    print("=" * 60)

    for query in queries:

        print(f"\nSearching: {query}")

        repositories = search_github_repositories(
            query=query,
            per_page=30
        )

        print(f"Found: {len(repositories)}")

        for repo in repositories:

            repo_id = repo.get("id")

            if repo_id is not None and repo_id not in all_repositories:
                all_repositories[repo_id] = transform_repository(repo)

    final_data = list(all_repositories.values())

    save_raw_data(final_data)

    print("\n" + "=" * 60)
    print(f"TOTAL UNIQUE GITHUB RECORDS: {len(final_data)}")
    print("=" * 60)