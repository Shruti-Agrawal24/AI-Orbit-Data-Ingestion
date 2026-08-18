from fastapi import FastAPI, HTTPException
import json


app = FastAPI(
    title="AI Orbit Data API",
    description="AI ecosystem data ingestion and discovery API",
    version="1.0.0"
)


DATA_FILE = "data/processed/deduplicated_records.json"
RELATIONSHIPS_FILE = "data/processed/relationships.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


# ---------------------------------------------------------
# ROOT
# ---------------------------------------------------------

@app.get("/")
def root():

    return {
        "project": "AI Orbit Data API",
        "status": "running",
        "records_endpoint": "/records",
        "relationships_endpoint": "/relationships",
        "docs": "/docs"
    }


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
def get_records_by_type(
    entity_type: str
):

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

    relationships = load_json(
        RELATIONSHIPS_FILE
    )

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