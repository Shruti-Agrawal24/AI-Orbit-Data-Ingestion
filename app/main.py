from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import json


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "processed" / "deduplicated_records.json"
RELATIONSHIPS_FILE = BASE_DIR / "data" / "processed" / "relationships.json"
FRONTEND_DIR = BASE_DIR / "app" / "frontend"


app = FastAPI(
    title="AI Orbit Data API",
    description="AI ecosystem data ingestion and discovery API",
    version="1.0.0"
)


# ---------------------------------------------------------
# STATIC FRONTEND
# ---------------------------------------------------------

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


# ---------------------------------------------------------
# ROOT - VISUAL DASHBOARD
# ---------------------------------------------------------

@app.get("/")
def root():
    return FileResponse(FRONTEND_DIR / "index.html")


# ---------------------------------------------------------
# ALL RECORDS
# ---------------------------------------------------------

@app.get("/records")
def get_records():

    records = load_json(DATA_FILE)

    return {
        "total": len(records),
        "records": records
    }


# ---------------------------------------------------------
# SINGLE RECORD
# ---------------------------------------------------------

@app.get("/records/{record_id}")
def get_record(record_id: str):

    records = load_json(DATA_FILE)

    for record in records:

        if record.get("id") == record_id:
            return record

    raise HTTPException(
        status_code=404,
        detail="Record not found"
    )


# ---------------------------------------------------------
# FILTER BY ENTITY TYPE
# ---------------------------------------------------------

@app.get("/records/type/{entity_type}")
def get_records_by_type(entity_type: str):

    records = load_json(DATA_FILE)

    filtered = [
        record
        for record in records
        if record.get("entity_type") == entity_type
    ]

    return {
        "entity_type": entity_type,
        "total": len(filtered),
        "records": filtered
    }


# ---------------------------------------------------------
# SEARCH RECORDS
# ---------------------------------------------------------

@app.get("/search")
def search_records(q: str):

    records = load_json(DATA_FILE)

    query = q.lower().strip()

    if not query:
        return {
            "query": q,
            "total": 0,
            "records": []
        }

    results = []

    for record in records:

        searchable_text = " ".join([
            str(record.get("name", "")),
            str(record.get("description", "")),
            str(record.get("source", "")),
            str(record.get("entity_type", "")),
            str(record.get("topics", "")),
            str(record.get("author", "")),
            str(record.get("channel", ""))
        ]).lower()

        if query in searchable_text:
            results.append(record)

    return {
        "query": q,
        "total": len(results),
        "records": results
    }


# ---------------------------------------------------------
# RELATIONSHIPS
# ---------------------------------------------------------

@app.get("/relationships")
def get_relationships():

    relationships = load_json(RELATIONSHIPS_FILE)

    return {
        "total": len(relationships),
        "relationships": relationships
    }


# ---------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }