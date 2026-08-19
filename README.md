# AI Orbit — Data Intelligence Platform

AI Orbit is an AI ecosystem discovery and knowledge platform that collects data from multiple AI-related sources, processes and structures the data into a common schema, identifies relationships between entities, validates the final dataset, and exposes the processed information through a FastAPI backend and an interactive web dashboard.

The platform is designed to make AI ecosystem data easier to:

**Discover → Connect → Understand**

---

## 🌐 Live Demo

**Deployed Application:**
https://ai-orbit-data-ingestion.onrender.com

**API Documentation:**
https://ai-orbit-data-ingestion.onrender.com/docs

**Health Check:**
https://ai-orbit-data-ingestion.onrender.com/health

---

## 🚀 Features

* Multi-source AI data ingestion
* Structured entity-based data model
* Data cleaning and normalization
* Duplicate detection and removal
* Data enrichment
* Entity categorization
* Relationship generation between entities
* Data quality validation
* FastAPI REST API
* Interactive web dashboard
* Entity Directory with search
* Clickable entity cards
* Individual entity detail view
* Real source links for repositories, videos, news, models, and tools
* Relationship visualization/list
* API documentation through Swagger
* Health-check endpoint
* Simple project startup using `run.py`

---

## 📊 Current Dataset

The current processed dataset contains:

| Metric              |   Count |
| ------------------- | ------: |
| Total Entities      | **256** |
| Repositories        | **127** |
| Models              |  **50** |
| News                |  **37** |
| Videos              |  **30** |
| Tools               |  **12** |
| Relationships       |  **97** |
| Entity Types        |   **5** |
| Validation Errors   |   **0** |
| Validation Warnings |   **0** |

The data is organized around five main entity types:

* `repository`
* `model`
* `news`
* `video`
* `tool`

---

## 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │    Data Sources     │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
          GitHub          Hugging Face       News
              │                │                │
              │             YouTube        Products
              └────────────────┼────────────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Data Ingestion    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Data Cleaning &     │
                    │ Normalization       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Deduplication &     │
                    │ Enrichment          │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Entity & Relationship│
                    │ Generation          │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Validation / Data   │
                    │ Quality Checks      │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Processed JSON Data │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     FastAPI API     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   AI Orbit Frontend │
                    │      Dashboard      │
                    └─────────────────────┘
```

---

# 📁 Project Structure

```text
AI-Orbit-Data-Ingestion/
│
├── app/
│   ├── main.py
│   │
│   └── frontend/
│       ├── index.html
│       ├── style.css
│       └── app.js
│
├── data/
│   ├── raw/
│   │   ├── github_raw.json
│   │   ├── huggingface_raw.json
│   │   ├── news_raw.json
│   │   ├── official_products_raw.json
│   │   └── youtube_raw.json
│   │
│   ├── processed/
│   │   ├── cleaned_records.json
│   │   ├── deduplicated_records.json
│   │   ├── huggingface_enriched.json
│   │   ├── normalized_records.json
│   │   └── relationships.json
│   │
│   └── final/
│       └── final processed datasets
│
├── requirements.txt
├── run.py
└── README.md
```

---

# 🔄 Data Pipeline

AI Orbit follows a multi-stage data processing pipeline.

```text
Discovery
    ↓
Extraction
    ↓
Cleaning
    ↓
Normalization
    ↓
Deduplication
    ↓
Classification
    ↓
Relationship Generation
    ↓
Validation
    ↓
Final Structured Dataset
    ↓
FastAPI API
    ↓
Interactive Dashboard
```

## 1. Data Discovery

AI-related information is collected from multiple sources, including:

* GitHub
* Hugging Face
* YouTube
* AI news sources
* Official AI product sources

Raw source data is stored in the `data/raw/` directory.

---

## 2. Data Cleaning

The collected records are cleaned to remove invalid, incomplete, or unnecessary information and to maintain a consistent structure.

---

## 3. Deduplication

Duplicate records are identified and removed so that the final dataset contains unique entities.

---

## 4. Normalization

Records from different sources are converted into a common entity structure.

A typical record contains fields such as:

```json
{
  "id": "unique-id",
  "entity_type": "repository",
  "name": "Example Repository",
  "description": "Repository description",
  "url": "https://github.com/example/repository",
  "categories": [],
  "source": {
    "name": "GitHub",
    "url": null
  },
  "metadata": {}
}
```

---

## 5. Enrichment

Additional information is added where available.

Depending on the entity type and source, this can include:

* Repository stars
* Programming language
* Owner information
* Last updated information
* Model information
* Categories
* Source-specific metadata

---

## 6. Entity Classification

Collected information is organized into five main entity types:

```text
repository
model
news
video
tool
```

This provides a consistent structure across different data sources.

---

## 7. Relationship Generation

Relationships are generated between relevant entities to create connections within the AI ecosystem.

The current dataset contains:

**97 relationships**

Relationships are represented in the form:

```text
Source Entity → Relationship Type → Target Entity
```

Example:

```text
prompts.chat → related_to → Gemini
```

---

## 8. Validation

The final dataset is checked for schema and data-quality issues.

Current validation result:

```text
Validation Errors:   0
Validation Warnings: 0
```

---

# ⚡ FastAPI Backend

The backend is implemented using **FastAPI** and serves the processed AI ecosystem data to the frontend.

The main backend application is located at:

```text
app/main.py
```

---

## API Endpoints

### Root

```text
GET /
```

Returns the API/application information.

---

### Records

```text
GET /records
```

Returns all available entity records.

Example:

```text
http://127.0.0.1:8000/records
```

---

### Individual Record

```text
GET /records/{record_id}
```

Returns a specific entity using its ID.

---

### Records by Type

```text
GET /records/type/{entity_type}
```

Returns entities belonging to a particular entity type.

Example:

```text
/records/type/repository
```

---

### Search

```text
GET /search?q=<query>
```

Searches the entity dataset.

Example:

```text
/search?q=unsloth
```

---

### Relationships

```text
GET /relationships
```

Returns the generated relationships between entities.

---

### Health Check

```text
GET /health
```

Checks whether the API is running correctly.

---

### API Documentation

```text
GET /docs
```

Opens the interactive Swagger API documentation provided by FastAPI.

---

# 🖥️ Frontend Dashboard

The frontend is built using:

* HTML5
* CSS3
* JavaScript

The frontend communicates directly with the FastAPI backend.

The frontend files are located in:

```text
app/frontend/
```

---

## Dashboard

The dashboard displays:

* Total entities
* Total relationships
* Number of entity types
* Validation status
* Entity distribution
* Recent entities
* Pipeline status

---

## Entity Directory

The Entity Directory allows users to:

* Browse all entities
* Search for entities
* Click an entity
* Open its detailed information
* View its entity type
* View its unique ID
* View its description
* View metadata
* Open the real source URL

For example, a repository such as `unsloth` can be selected from the Entity Directory and its actual GitHub repository can be opened.

The source URL is detected from available fields such as:

```text
record.url
record.source.url
record.metadata.html_url
record.metadata.url
record.metadata.video_url
record.metadata.web_url
record.metadata.link
record.link
record.source_url
record.external_url
```

The source name can also be detected automatically for common platforms such as:

* GitHub
* YouTube
* Hugging Face
* arXiv
* TechCrunch
* The Verge
* VentureBeat

---

## Entity Details

When an entity is clicked, the dashboard opens a detailed view containing:

```text
Entity Type
Name
Description
ID
Source
Entity Type
Metadata
Real Source Link
```

The **Open Source** button takes the user directly to the original source whenever a valid URL is available.

---

## Relationships

The Relationships section displays connections between AI ecosystem entities.

Each relationship is displayed as:

```text
Source Entity → Relationship Type → Target Entity
```

Example:

```text
prompts.chat → related_to → Gemini
```

The page also displays:

* Total relationship count
* Graph connection status
* Individual relationship records

Current relationship count:

```text
97
```

---

# ▶️ Running the Project

There are two ways to start the application.

## Method 1 — Using `run.py`

The project includes a root-level `run.py` file to make starting the application easier.

From the project root directory:

```bash
python run.py
```

The application starts the FastAPI server using Uvicorn.

For local access, open:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

---

## Method 2 — Using Uvicorn Directly

The FastAPI application can also be started directly using:

```bash
uvicorn app.main:app --reload
```

The application will normally be available at:

```text
http://127.0.0.1:8000
```

---

# 🛠️ Installation

## 1. Clone the repository

```bash
git clone https://github.com/Shruti-Agrawal24/AI-Orbit-Data-Ingestion.git
cd AI-Orbit-Data-Ingestion
```

---

## 2. Create a virtual environment

```bash
python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Run the application

Recommended:

```bash
python run.py
```

Then open:

```text
http://127.0.0.1:8000
```

---

# 🧪 Data Quality

The project includes a validation stage to ensure that processed records follow the expected structure and contain valid data.

Current validation status:

```text
Entities:             256
Relationships:         97
Entity Types:           5
Validation Errors:      0
Validation Warnings:    0
```

The current processed dataset passed the implemented validation checks.

---

# 🔗 Example Entity

Example repository record:

```json
{
  "id": "c377f733-d3b6-4b3d-b596-de7e468e65b1",
  "entity_type": "repository",
  "name": "unsloth",
  "description": "Local UI to run and train LLMs and diffusion models.",
  "url": "https://github.com/unslothai/unsloth",
  "categories": [
    "agent",
    "ai",
    "fine-tuning",
    "llm",
    "python",
    "qwen"
  ],
  "source": {
    "name": "GitHub",
    "url": null
  },
  "metadata": {
    "full_name": "unslothai/unsloth",
    "primary_language": "Python",
    "owner": "unslothai"
  }
}
```

The important point is that the actual entity URL is preserved in the `url` field, allowing the frontend to open the original source.

---

# 🛠️ Technologies Used

* **Python**
* **FastAPI**
* **Uvicorn**
* **JavaScript**
* **HTML5**
* **CSS3**
* **JSON**
* **BeautifulSoup**
* **REST APIs**
* **Web Scraping**
* **GitHub**
* **Hugging Face**
* **YouTube**
* **AI News Sources**

---

# 🎯 Project Goal

AI Orbit transforms scattered AI ecosystem information into a structured and connected knowledge layer.

Instead of viewing repositories, models, tools, videos, and news as isolated pieces of information, the platform provides a unified system where users can:

```text
Discover → Connect → Understand
```

The final result is an interactive AI ecosystem data platform with:

* Structured entities
* Entity relationships
* Searchable records
* Source traceability
* Data validation
* API access
* Interactive visualization

---

# 📌 Project Status

**Status: Completed**

Current implementation includes:

* ✅ Data discovery
* ✅ Data ingestion
* ✅ Data cleaning
* ✅ Deduplication
* ✅ Normalization
* ✅ Enrichment
* ✅ Entity classification
* ✅ Relationship generation
* ✅ Data validation
* ✅ FastAPI backend
* ✅ REST API endpoints
* ✅ Interactive dashboard
* ✅ Entity Directory
* ✅ Entity search
* ✅ Clickable entity details
* ✅ Real source links
* ✅ Relationship view
* ✅ API documentation
* ✅ Health check
* ✅ `run.py` application launcher
* ✅ Deployed application
* ✅ README documentation

---

# 👩‍💻 Author

**Shrestha Agrawal**

AI / Machine Learning Engineering Project

## AI Orbit — Data Intelligence Platform

**Discover. Connect. Understand.**
