# CypherNex
## AI-Powered Digital Threat Intelligence and Investigation Assistant

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-TypeScript-61DAFB.svg)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Deployment-Docker-2496ED.svg)](https://www.docker.com/)
[![MLflow](https://img.shields.io/badge/MLflow-Tracking-0194E2.svg)](https://mlflow.org/)

CypherNex is an AI-powered digital threat intelligence and investigation assistant designed to collect, process, analyze, and correlate cybersecurity threat intelligence from public sources.

The platform combines threat intelligence ingestion, indicator extraction, document processing, retrieval-augmented generation (RAG), relationship analysis, and AI-assisted investigation to help analysts understand suspicious indicators and discover connections across threat intelligence evidence.

The system uses a modular backend architecture, a React and TypeScript frontend, PostgreSQL for persistent storage, local embedding generation through Ollama, Groq for LLM-powered analysis, and MLflow for experiment tracking.

---

# Table of Contents

- [Implemented Capabilities](#implemented-capabilities)
- [System Architecture](#system-architecture)
- [Threat Intelligence Sources](#threat-intelligence-sources)
- [Threat Intelligence Relationship Graph](#threat-intelligence-relationship-graph)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Local Setup](#local-setup)
- [Document Upload and Processing](#document-upload-and-processing)
- [Threat Intelligence Ingestion](#threat-intelligence-ingestion)
- [Indicator Extraction and Relationship Analysis](#indicator-extraction-and-relationship-analysis)
- [Retrieval-Augmented Generation](#retrieval-augmented-generation)
- [AI-Powered Investigation](#ai-powered-investigation)
- [Risk Assessment](#risk-assessment)
- [API Overview](#api-overview)
- [DVC and Reproducible RAG Evaluation](#dvc-and-reproducible-rag-evaluation)
- [MLflow Experiment Tracking](#mlflow-experiment-tracking)
- [Docker Deployment](#docker-deployment)
- [Database and Data Management](#database-and-data-management)
- [Tests and Quality Checks](#tests-and-quality-checks)
- [Architecture and Implementation Notes](#architecture-and-implementation-notes)
- [Limitations and Future Improvements](#limitations-and-future-improvements)
- [Security Considerations](#security-considerations)
- [Contributing](#contributing)
- [Author](#author)
- [License](#license)

---

# Implemented Capabilities

CypherNex provides the following implemented capabilities:

### 1. Threat Intelligence Ingestion
- Integration with URLhaus.
- Integration with MalwareBazaar.
- Integration with Feodo Tracker.
- Integration with SSLBL.
- Retrieval of publicly available threat intelligence records.
- Source-aware ingestion and duplicate handling.
- Persistent storage of documents and indicators.

### 2. Document Processing
- Upload and management of threat intelligence documents.
- Document processing and text extraction.
- Indicator extraction from uploaded documents.
- Document-to-indicator associations.
- Document-level investigation and visualization.

### 3. Indicator Management
- Extraction and storage of common threat indicators:
  - IP addresses
  - Hostnames and domains
  - URLs
  - MD5 hashes
  - SHA1 hashes
  - SHA256 hashes
- Association of extracted indicators with their source documents.
- Indicator categorization and evidence tracking.

### 4. Threat Relationship Analysis
- Document-to-indicator relationship mapping.
- Shared-indicator relationship discovery.
- Metadata-based relationship discovery.
- Temporal proximity analysis.
- Shared reporter and tag analysis.
- URL-path similarity analysis.
- Global threat intelligence graph.
- Individual document relationship graph.

### 5. AI-Powered Investigation
- LLM-powered threat intelligence analysis.
- Retrieval of relevant indexed document chunks.
- Context-aware investigation using retrieved evidence.
- Source-based investigation results.
- Modular LLM provider architecture.

### 6. Retrieval-Augmented Generation
- Document chunking and indexing.
- Local embedding generation using BGE-M3.
- Vector similarity-based retrieval.
- Context retrieval for AI-powered investigation.
- Persistent embedding storage in PostgreSQL.

### 7. Evaluation and Experiment Tracking
- RAG evaluation metrics.
- Precision@K.
- Recall@K.
- Mean Reciprocal Rank (MRR).
- Retrieval latency measurement.
- MLflow experiment tracking.
- DVC-based evaluation workflow.

### 8. Interactive Frontend
- Dashboard and threat intelligence views.
- Document upload and management.
- Threat indicator visualization.
- Interactive global relationship graph.
- Document-specific relationship graph.
- Investigation results and supporting evidence.

---

# System Architecture

CypherNex follows a modular architecture in which the frontend communicates with a FastAPI backend. The backend coordinates ingestion, document processing, indicator extraction, relationship analysis, retrieval, and AI-powered investigation.

PostgreSQL stores the platform's persistent data, Ollama generates local embeddings, Groq provides LLM-powered analysis, and MLflow tracks evaluation and investigation experiments.

## Architecture Diagram

```mermaid
flowchart TB
    USER(["Cybersecurity Analyst"])

    subgraph FRONTEND["Presentation Layer"]
        UI["React + TypeScript"]
        DASH["Threat Intelligence Dashboard"]
        DOCUI["Document Management"]
        GRAPHUI["Interactive Threat Graph"]
        INVESTUI["AI Investigation Interface"]

        UI --> DASH
        UI --> DOCUI
        UI --> GRAPHUI
        UI --> INVESTUI
    end

    subgraph BACKEND["Application Layer - FastAPI"]
        API["REST API"]
        INGEST["Threat Intelligence Ingestion"]
        DOCS["Document Processing"]
        EXTRACT["Indicator Extraction"]
        REL["Relationship Analysis"]
        RETRIEVE["RAG Retrieval"]
        INVEST["Investigation Orchestration"]
        RISK["Evidence and Risk Analysis"]

        API --> INGEST
        API --> DOCS
        API --> GRAPHUI
        API --> INVEST
        DOCS --> EXTRACT
        EXTRACT --> REL
        INVEST --> RETRIEVE
        RETRIEVE --> RISK
    end

    subgraph SOURCES["External Threat Intelligence Sources"]
        URLHAUS["URLhaus"]
        MB["MalwareBazaar"]
        FEODO["Feodo Tracker"]
        SSLBL["SSLBL"]
    end

    subgraph AI["AI and Embedding Services"]
        OLLAMA["Ollama - BGE-M3 Embeddings"]
        GROQ["Groq - LLM Analysis"]
    end

    subgraph STORAGE["Persistence and Observability"]
        DB[("PostgreSQL")]
        CHUNKS["Document Chunks and Embeddings"]
        MLFLOW["MLflow Tracking"]
        DVC["DVC Evaluation Workflow"]
    end

    USER --> UI
    UI --> API

    URLHAUS --> INGEST
    MB --> INGEST
    FEODO --> INGEST
    SSLBL --> INGEST

    INGEST --> DB
    DOCS --> DB
    EXTRACT --> DB
    REL --> DB

    DOCS --> OLLAMA
    OLLAMA --> CHUNKS
    CHUNKS --> DB
    DB --> RETRIEVE

    RETRIEVE --> INVEST
    INVEST --> GROQ
    GROQ --> RISK

    INVEST --> MLFLOW
    RETRIEVE --> MLFLOW
    DVC --> MLFLOW

    DB --> API
    REL --> GRAPHUI
    RISK --> INVESTUI

    classDef user fill:#172554,stroke:#60A5FA,color:#FFFFFF,stroke-width:2px
    classDef frontend fill:#164E63,stroke:#22D3EE,color:#FFFFFF,stroke-width:1.5px
    classDef backend fill:#312E81,stroke:#A5B4FC,color:#FFFFFF,stroke-width:1.5px
    classDef source fill:#14532D,stroke:#4ADE80,color:#FFFFFF,stroke-width:1.5px
    classDef ai fill:#713F12,stroke:#FBBF24,color:#FFFFFF,stroke-width:1.5px
    classDef storage fill:#581C87,stroke:#C084FC,color:#FFFFFF,stroke-width:1.5px

    class USER user
    class UI,DASH,DOCUI,GRAPHUI,INVESTUI frontend
    class API,INGEST,DOCS,EXTRACT,REL,RETRIEVE,INVEST,RISK backend
    class URLHAUS,MB,FEODO,SSLBL source
    class OLLAMA,GROQ ai
    class DB,CHUNKS,MLFLOW,DVC storage
```

## Main Data Flow

1. Public threat intelligence feeds provide threat records.
2. The ingestion services retrieve and normalize source data.
3. Documents and indicators are stored in PostgreSQL.
4. Uploaded documents are processed and relevant indicators are extracted.
5. Document chunks are generated and embedded using BGE-M3 through Ollama.
6. The relationship service identifies connections between documents and indicators.
7. The retrieval service finds relevant indexed content for investigation queries.
8. The investigation workflow sends retrieved context to the configured LLM provider.
9. Investigation results and supporting evidence are returned through the API.
10. The frontend presents threat intelligence, investigation results, and relationship graphs.

---

# Threat Intelligence Sources

CypherNex integrates with publicly available threat intelligence sources.

| Source | Description | Data Focus |
|---|---|---|
| [URLhaus](https://urlhaus.abuse.ch/) | Malware distribution URL intelligence | Malicious URLs and associated indicators |
| [MalwareBazaar](https://bazaar.abuse.ch/) | Malware sample intelligence | Malware hashes and sample metadata |
| [Feodo Tracker](https://feodotracker.abuse.ch/) | Botnet command-and-control intelligence | IP addresses and C2 infrastructure |
| [SSLBL](https://sslbl.abuse.ch/) | SSL-based malicious infrastructure intelligence | SHA1 fingerprints and SSL certificate records |

These sources provide complementary threat intelligence data. Their records are ingested into a common data model to support searching, correlation, and investigation.

## Ingestion Data Snapshot

The following represents the recorded database state from the November 2026 ingestion verification.

| Source | Documents |
|---|---:|
| URLhaus | 70 |
| MalwareBazaar | 206 |
| Feodo Tracker | 5 |
| SSLBL | 11,349 |
| **Total** | **11,630** |

### Indicator Distribution

| Indicator Type | Count |
|---|---:|
| Hostnames | 4 |
| IP addresses | 59 |
| MD5 | 206 |
| SHA1 | 11,555 |
| SHA256 | 206 |
| URLs | 70 |
| **Total** | **12,100** |

The database also contained **12,112 document-indicator associations** at the time of verification.

These counts are a project data snapshot and may change when additional source records are ingested.

---

# Threat Intelligence Relationship Graph

CypherNex includes a relationship analysis layer that connects documents and indicators to help analysts explore shared evidence.

The graph is designed to distinguish between direct document-indicator associations and relationships discovered through shared attributes.

## Professional Relationship Graph

The following diagram illustrates the logical structure of the threat intelligence graph. It is a conceptual representation of the data model, not a claim that the example entities are actual records in the database.

```mermaid
flowchart LR
    subgraph DOCUMENTS["THREAT INTELLIGENCE DOCUMENTS"]
        direction TB
        D1["Document A<br/>Threat Report"]
        D2["Document B<br/>Malware Intelligence"]
        D3["Document C<br/>Infrastructure Report"]
    end

    subgraph INDICATORS["OBSERVED INDICATORS"]
        direction TB
        IP["IP Address<br/>192.0.2.10"]
        SHA["SHA256<br/>File Hash"]
        URL["URL<br/>Example URL"]
        DOMAIN["Domain<br/>example.test"]
    end

    subgraph EVIDENCE["RELATIONSHIP EVIDENCE"]
        direction TB
        E1["Shared Indicator"]
        E2["Shared URL Path"]
        E3["Temporal Proximity"]
        E4["Shared Metadata"]
    end

    D1 -->|"Document association"| IP
    D1 -->|"Document association"| SHA
    D2 -->|"Document association"| SHA
    D2 -->|"Document association"| URL
    D3 -->|"Document association"| IP
    D3 -->|"Document association"| DOMAIN

    IP -.->|"Observed across documents"| E1
    SHA -.->|"Observed across documents"| E1
    URL -.->|"Matching path evidence"| E2
    DOMAIN -.->|"Time-based evidence"| E3
    D1 -.->|"Metadata comparison"| E4
    D2 -.->|"Metadata comparison"| E4

    classDef document fill:#172554,stroke:#60A5FA,color:#FFFFFF,stroke-width:2px
    classDef ip fill:#7C2D12,stroke:#FB923C,color:#FFFFFF,stroke-width:2px
    classDef hash fill:#701A75,stroke:#E879F9,color:#FFFFFF,stroke-width:2px
    classDef url fill:#164E63,stroke:#22D3EE,color:#FFFFFF,stroke-width:2px
    classDef domain fill:#14532D,stroke:#4ADE80,color:#FFFFFF,stroke-width:2px
    classDef evidence fill:#3F3F46,stroke:#D4D4D8,color:#FFFFFF,stroke-width:1.5px

    class D1,D2,D3 document
    class IP ip
    class SHA hash
    class URL url
    class DOMAIN domain
    class E1,E2,E3,E4 evidence
```

## Graph Components

### Document Nodes
Represent ingested threat intelligence records and uploaded investigation documents.

### Indicator Nodes
Represent extracted or ingested observables, including:
- IP addresses
- Hostnames and domains
- URLs
- MD5 hashes
- SHA1 hashes
- SHA256 hashes

### Direct Document-Indicator Associations
Represent the relationship between a document and an indicator observed in that document.

### Discovered Relationships
Represent connections identified through shared indicators or other matching evidence.

The relationship analysis service considers evidence such as:

| Evidence Type | Description |
|---|---|
| Shared indicator | Documents contain the same indicator |
| Shared tag | Documents have matching metadata tags |
| Shared reporter | Documents share a reporting source or reporter |
| URL path | Documents contain matching URL path information |
| Temporal proximity | Documents have observations within a defined time window |

## Evidence Strength

The relationship service uses evidence-strength weights to prioritize different types of observed connections.

| Evidence Type | Weight |
|---|---:|
| SHA256 | 0.98 |
| SHA1 | 0.96 |
| MD5 | 0.94 |
| IP address | 0.90 |
| Hostname / Domain | 0.85 |
| URL | 0.80 |
| Metadata tag | 0.25 |
| URL path | 0.20 |
| Temporal proximity | 0.15 |
| Reporter | 0.10 |

These values represent configured evidence-strength weights. They are **not probabilities, confidence percentages, or threat-actor attribution scores**.

A shared indicator or metadata attribute does not independently prove that two documents belong to the same campaign, malware family, infrastructure operator, or threat actor.

## Graph Views

CypherNex provides two primary graph perspectives:

1. **Global Threat Intelligence Graph:** Provides an overview of documents, indicators, and their recorded or discovered relationships.
2. **Document-Specific Graph:** Displays the indicators and relationships associated with an individual uploaded document.

The frontend uses interactive graph visualization to help analysts explore these connections.

---

# Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Frontend Language | TypeScript |
| Build Tool | Vite |
| Graph Visualization | React Flow |
| Backend | Python |
| API Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Embedding Model | BGE-M3 |
| Embedding Runtime | Ollama |
| LLM Provider | Groq |
| LLM Model | `openai/gpt-oss-20b` |
| Vector Storage | PostgreSQL JSONB |
| Experiment Tracking | MLflow |
| Evaluation Versioning | DVC |
| Containerization | Docker and Docker Compose |

## LLM Architecture

CypherNex uses a modular LLM provider design so that the application can work with different supported language model providers.

The active configuration uses Groq with:

```env
GROQ_MODEL=openai/gpt-oss-20b
```

The provider abstraction separates LLM integration from the main investigation workflow.

## Embedding Architecture

BGE-M3 is used to generate document embeddings locally through Ollama.

```env
EMBEDDING_MODEL=bge-m3
```

The generated embeddings are associated with document chunks and stored in PostgreSQL using JSONB.

---

# Repository Structure

The repository is organized into frontend, backend, infrastructure, and evaluation components.

```text
cyphernex-threat-intelligence/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── ingestion/
│   │   │   │   ├── documents.py
│   │   │   │   ├── graph.py
│   │   │   │   └── ...
│   │   │
│   │   ├── core/
│   │   ├── db/
│   │   ├── integrations/
│   │   │   ├── urlhaus_client.py
│   │   │   ├── malwarebazaar_client.py
│   │   │   ├── feodo_tracker_client.py
│   │   │   └── sslbl_client.py
│   │   │
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── ai/
│   │   │   ├── documents/
│   │   │   ├── ingestion/
│   │   │   └── ...
│   │   │
│   │   └── main.py
│   │
│   ├── alembic/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── features/
│   │   │   ├── documents/
│   │   │   └── ...
│   │   ├── components/
│   │   ├── services/
│   │   └── ...
│   │
│   ├── public/
│   ├── Dockerfile
│   └── package.json
│
├── dvc.yaml
├── params.yaml
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

The structure above represents the main architectural organization. Individual modules and files may vary as the project evolves.

---

# Local Setup

## Prerequisites

Install the following software:

- Git
- Python 3.12
- Node.js and npm
- Docker Desktop
- Docker Compose
- Ollama

The project uses Python 3.12 in its backend Docker image.

## 1. Clone the Repository

```powershell
git clone <YOUR_REPOSITORY_URL>
cd cyphernex-threat-intelligence
```

Replace `<YOUR_REPOSITORY_URL>` with the actual Git repository URL.

## 2. Configure Environment Variables

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

Configure the required database, LLM, and embedding settings.

Example configuration:

```env
GROQ_MODEL=openai/gpt-oss-20b
EMBEDDING_MODEL=bge-m3
```

Add your own Groq API key and other required environment values in `.env`.

Do not commit `.env` or API keys to version control.

## 3. Install the Embedding Model

Start Ollama and download BGE-M3:

```powershell
ollama pull bge-m3
```

Verify the installed model:

```powershell
ollama list
```

When the backend runs inside Docker Desktop on Windows, the Ollama service can be reached through:

```text
http://host.docker.internal:11434
```

Configure the embedding service URL accordingly in the backend environment.

## 4. Start the Application

Build and start the services:

```powershell
docker compose up -d --build
```

Check service status:

```powershell
docker compose ps
```

View backend logs:

```powershell
docker compose logs -f backend
```

View frontend logs:

```powershell
docker compose logs -f frontend
```

## 5. Access the Application

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| OpenAPI Schema | http://localhost:8000/openapi.json |
| MLflow | http://localhost:5000 |
| Backend Health | http://localhost:8000/health |

The exact host ports depend on the Docker Compose configuration.

---

# Document Upload and Processing

CypherNex supports uploading threat intelligence documents for processing and investigation.

The document processing workflow includes:

1. Document upload through the frontend.
2. Backend document validation and processing.
3. Text extraction.
4. Indicator extraction.
5. Document-indicator association creation.
6. Document chunk generation.
7. Embedding generation through BGE-M3.
8. Storage of document content, indicators, and embeddings.
9. Availability of indexed content for retrieval and investigation.

Uploaded documents can be inspected through the document management interface.

The document-specific graph provides a visual representation of the indicators and recorded relationships associated with a selected document.

---

# Threat Intelligence Ingestion

CypherNex supports ingestion from four public threat intelligence sources.

| Integration | Purpose |
|---|---|
| URLhaus | Malicious URL intelligence |
| MalwareBazaar | Malware sample and hash intelligence |
| Feodo Tracker | Botnet C2 infrastructure intelligence |
| SSLBL | SSL certificate and malicious infrastructure intelligence |

## Ingestion Endpoints

The backend exposes ingestion routes under `/api/ingestion/`.

| Endpoint | Description |
|---|---|
| `POST /api/ingestion/urlhaus` | Ingest URLhaus records |
| `POST /api/ingestion/malwarebazaar` | Ingest MalwareBazaar records |
| `POST /api/ingestion/feodo-tracker` | Ingest Feodo Tracker records |
| `POST /api/ingestion/sslbl` | Ingest SSLBL records |

The ingestion services normalize records, handle existing entries, and persist documents, indicators, and their associations.

Duplicate handling helps avoid repeatedly creating the same source records.

---

# Indicator Extraction and Relationship Analysis

The indicator extraction service identifies relevant cybersecurity observables from processed documents.

Supported indicator categories include:

| Category | Examples |
|---|---|
| IP address | IPv4 addresses |
| Hostname / Domain | Domain names and hostnames |
| URL | HTTP and HTTPS URLs |
| MD5 | 32-character hexadecimal hashes |
| SHA1 | 40-character hexadecimal hashes |
| SHA256 | 64-character hexadecimal hashes |

Extracted indicators are stored and linked to their originating documents.

## Relationship Discovery

The relationship service analyzes document and indicator associations to identify potential connections.

The analysis includes:

- Shared indicators.
- Shared metadata tags.
- Shared reporters.
- URL path similarities.
- Temporal proximity.

The service uses evidence-strength weights to distinguish stronger indicator matches from weaker metadata similarities.

Relationship discovery should be interpreted as evidence correlation rather than definitive attribution.

---

# Retrieval-Augmented Generation

CypherNex uses Retrieval-Augmented Generation (RAG) to provide relevant document context to the AI investigation workflow.

Instead of relying only on the LLM's internal knowledge, the system retrieves relevant information from its indexed threat intelligence documents.

## RAG Workflow

```mermaid
flowchart TD
    Q["Investigation Query"]
    EMB["Generate Query Embedding"]
    SEARCH["Similarity-Based Retrieval"]
    STORE[("Indexed Document Chunks")]
    CONTEXT["Retrieved Evidence Context"]
    LLM["LLM Analysis"]
    ANSWER["Investigation Response"]

    Q --> EMB
    EMB --> SEARCH
    STORE --> SEARCH
    SEARCH --> CONTEXT
    CONTEXT --> LLM
    Q --> LLM
    LLM --> ANSWER

    classDef input fill:#164E63,stroke:#22D3EE,color:#FFFFFF
    classDef retrieval fill:#312E81,stroke:#A5B4FC,color:#FFFFFF
    classDef storage fill:#581C87,stroke:#C084FC,color:#FFFFFF
    classDef output fill:#14532D,stroke:#4ADE80,color:#FFFFFF

    class Q input
    class EMB,SEARCH,CONTEXT,LLM retrieval
    class STORE storage
    class ANSWER output
```

## Embedding Generation

The project uses:

- Model: BGE-M3
- Runtime: Ollama
- Embedding storage: PostgreSQL JSONB

The embedding process converts document chunks into numerical vectors that can be compared during retrieval.

## Retrieval Process

1. The investigation query is converted into an embedding.
2. The retrieval service compares the query against indexed document chunk embeddings.
3. Relevant chunks are selected.
4. Retrieved content is assembled into investigation context.
5. The LLM analyzes the query using the supplied context.
6. The response is returned with available supporting evidence.

The current implementation stores embedding vectors in JSONB. A dedicated pgvector-based retrieval implementation is a possible future improvement.

---

# AI-Powered Investigation

The investigation workflow combines retrieval, LLM analysis, and evidence handling.

The active LLM integration uses Groq with the `openai/gpt-oss-20b` model.

The investigation process is designed to:

- Accept an investigation query.
- Retrieve relevant threat intelligence context.
- Analyze retrieved evidence.
- Generate an AI-assisted response.
- Preserve references to supporting source material where available.
- Track relevant execution and evaluation information.

The LLM provider is modular so that different supported providers can be integrated without redesigning the entire investigation pipeline.

AI-generated findings should be reviewed against their underlying evidence before operational decisions are made.

---

# Risk Assessment

CypherNex uses indicator types and relationship evidence to support threat investigation and prioritization.

Evidence-strength weights are used to differentiate direct technical matches from weaker contextual similarities.

Examples of stronger evidence include matching cryptographic hashes, IP addresses, and URLs.

Examples of weaker contextual evidence include shared tags, reporter information, URL path similarity, and temporal proximity.

These signals can help analysts prioritize investigation leads, but they should not be interpreted as proof of malicious activity, common ownership, or threat-actor attribution.

Risk assessment should consider the original source, observation context, data quality, and corroborating evidence.

---

# API Overview

CypherNex exposes backend functionality through REST API endpoints.

The interactive API documentation is available at:

```text
http://localhost:8000/docs
```

The OpenAPI specification is available at:

```text
http://localhost:8000/openapi.json
```

## Main API Areas

| API Area | Purpose |
|---|---|
| Health | Backend health verification |
| Documents | Upload and manage documents |
| Ingestion | Import external threat intelligence |
| Indicators | Access indicator information |
| Graph | Retrieve graph and relationship data |
| Investigation | Run AI-assisted investigations |

## Known Graph Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/graph/` | Retrieve the global graph |
| `GET` | `/api/graph/documents/{document_id}` | Retrieve a document-specific graph |
| `POST` | `/api/graph/discover` | Run relationship discovery |

## Ingestion Endpoints

| Method | Endpoint |
|---|---|
| `POST` | `/api/ingestion/urlhaus` |
| `POST` | `/api/ingestion/malwarebazaar` |
| `POST` | `/api/ingestion/feodo-tracker` |
| `POST` | `/api/ingestion/sslbl` |

For exact request parameters, response schemas, and additional routes, use the running OpenAPI documentation.

---

# DVC and Reproducible RAG Evaluation

CypherNex uses DVC to support reproducible evaluation workflows.

The evaluation configuration includes retrieval parameters and evaluation metrics.

The configured retrieval setting includes:

```yaml
rag_evaluation:
  k: 5
```

The evaluation process measures retrieval quality using:

- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)
- Retrieval latency

## Recorded Evaluation Snapshot

The following values represent a recorded evaluation run:

| Metric | Recorded Value |
|---|---:|
| K | 5 |
| Precision@5 | 0.20 |
| Recall@5 | 0.60 |
| MRR | 0.60 |
| Retrieval Latency | 5786.74 ms |

These are baseline measurements from a recorded run, not guaranteed performance values for every query or environment.

DVC helps maintain reproducibility by tracking evaluation inputs, parameters, and related artifacts.

---

# MLflow Experiment Tracking

CypherNex integrates MLflow for experiment and execution tracking.

MLflow runs as a Docker-managed service.

The backend uses the tracking URI:

```env
MLFLOW_TRACKING_URI=http://mlflow:5000
```

The configured experiment is:

```text
cyphernex-rag-evaluation
```

MLflow supports tracking relevant investigation and retrieval execution information.

The investigation workflow includes tracking around:

- Investigation execution.
- Retrieval operations.
- LLM analysis.

The MLflow interface is available at:

```text
http://localhost:5000
```

MLflow is managed through Docker Compose alongside the backend, frontend, and database services.

---

# Docker Deployment

The application uses Docker Compose to manage its primary services.

The main services include:

| Service | Responsibility |
|---|---|
| Backend | FastAPI application |
| Frontend | React application |
| Database | PostgreSQL |
| MLflow | Experiment tracking |

## Common Docker Commands

Start all services:

```powershell
docker compose up -d
```

Build and start:

```powershell
docker compose up -d --build
```

Check service status:

```powershell
docker compose ps
```

View all service logs:

```powershell
docker compose logs -f
```

View backend logs:

```powershell
docker compose logs -f backend
```

Restart the backend:

```powershell
docker compose restart backend
```

Stop services:

```powershell
docker compose down
```

The normal `docker compose down` command stops and removes containers and networks while preserving named volumes. Avoid using `docker compose down -v` unless database and other persistent volume deletion is explicitly intended.

---

# Database and Data Management

PostgreSQL is the primary persistent storage layer.

The database stores the platform's core entities, including:

| Entity | Purpose |
|---|---|
| Documents | Source and uploaded threat intelligence documents |
| Indicators | Extracted and ingested observables |
| Document Indicators | Associations between documents and indicators |
| Relationships | Discovered relationship evidence |
| Findings | Investigation findings |
| Citations | Supporting evidence references |
| Document Chunks | Indexed document content and embeddings |

Database schema changes are managed through Alembic migrations.

The application uses SQLAlchemy for database interaction.

The current embedding implementation stores vector data in PostgreSQL JSONB rather than a dedicated pgvector column.

---

# Tests and Quality Checks

Testing and verification should cover the major application components.

Recommended verification areas include:

### Backend
- API health endpoint.
- Document upload and processing.
- Threat intelligence ingestion.
- Indicator extraction.
- Database persistence.
- Graph retrieval.
- Investigation workflow.
- RAG retrieval and evaluation.

### Frontend
- Dashboard loading.
- Document upload.
- Document list and details.
- Global threat graph.
- Document-specific graph.
- Investigation interface.
- API error handling.

### Infrastructure
- Docker Compose service health.
- PostgreSQL connectivity.
- Ollama embedding service connectivity.
- Groq provider configuration.
- MLflow tracking availability.

Useful commands:

```powershell
docker compose ps
```

```powershell
docker compose logs --tail=100 backend
```

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/health"
```

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/openapi.json"
```

Run backend and frontend test commands according to their respective project configurations.

---

# Architecture and Implementation Notes

## Modular Backend

The backend separates API routes, integrations, data models, and business logic into dedicated modules.

This makes it easier to maintain ingestion providers, document processing, graph analysis, and AI services independently.

## Source-Aware Data Processing

Threat intelligence records retain their source context so that analysts can trace observations back to their originating feeds or uploaded documents.

## Evidence-Based Correlation

The relationship layer prioritizes observable evidence and metadata matches.

A discovered relationship indicates a potential connection that requires interpretation and validation. It does not automatically establish causation or attribution.

## Modular AI Provider

The LLM provider abstraction allows the project to support different providers while keeping the investigation workflow separate from provider-specific implementation.

## Local Embedding Generation

BGE-M3 embeddings are generated locally through Ollama, reducing dependence on paid embedding APIs.

## Persistent Experiment Tracking

MLflow is managed through Docker Compose and provides a consistent tracking service for evaluation and investigation workflows.

---

# Limitations and Future Improvements

The current implementation provides an extensible foundation for threat intelligence ingestion and AI-assisted investigation. Several areas can be improved further.

### Potential Improvements

1. **Dedicated Vector Database Integration**
   - Migrate JSONB embedding storage to PostgreSQL pgvector.
   - Improve scalable vector similarity retrieval.

2. **Advanced Relationship Analysis**
   - Improve relationship discovery performance.
   - Add configurable relationship thresholds.
   - Introduce stronger evidence validation.
   - Improve graph filtering and exploration.

3. **Additional Threat Intelligence Sources**
   - Integrate more reputable public threat intelligence feeds.
   - Support additional source formats and schemas.

4. **Advanced Investigation**
   - Improve multi-document reasoning.
   - Strengthen evidence-grounded responses.
   - Improve citation coverage and source traceability.

5. **Evaluation Improvements**
   - Expand the evaluation dataset.
   - Add more retrieval metrics.
   - Compare embedding and retrieval configurations.
   - Track model performance across experiments.

6. **Graph Visualization**
   - Improve large graph rendering.
   - Add filtering by indicator type and relationship type.
   - Improve graph clustering and navigation.

7. **Security and Access Control**
   - Add authentication and role-based access control.
   - Improve audit logging.
   - Add stronger API protection.

These are potential future improvements and should not be interpreted as already implemented functionality.

---

# Security Considerations

Threat intelligence platforms process potentially malicious data. Appropriate safeguards are important.

- Keep API keys and credentials in environment variables.
- Do not commit `.env` files or secrets to source control.
- Validate uploaded files before processing.
- Treat external threat intelligence content as untrusted input.
- Avoid executing downloaded malware samples.
- Restrict access to internal services and database credentials.
- Validate and sanitize user-provided input.
- Review AI-generated findings against their supporting evidence.
- Avoid treating shared indicators as definitive attribution.
- Use appropriate access controls before exposing the application beyond a trusted development environment.

---

# Contributing

Contributions and improvements are welcome.

A typical contribution workflow:

1. Fork the repository.
2. Create a feature branch.
3. Implement the change.
4. Run relevant tests.
5. Commit your changes.
6. Submit a pull request with a clear description.

Keep changes modular and document new integrations, API endpoints, and evaluation requirements.

---

# Author

**Farhan Naeem**

Project: **CypherNex – AI-Powered Digital Threat Intelligence and Investigation Assistant**

---

# License

This project is developed as part of an internship assignment.

Add an appropriate open-source license before distributing the repository publicly.

---

**CypherNex — Turning Threat Intelligence into Investigative Evidence.**
