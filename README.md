# CypherNex
## AI-Powered Digital Threat Intelligence and Investigation Assistant

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-TypeScript-61DAFB.svg)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Deployment-Docker-2496ED.svg)](https://www.docker.com/)
[![MLflow](https://img.shields.io/badge/MLflow-Tracking-0194E2.svg)](https://mlflow.org/)

![Project Status](https://img.shields.io/badge/status-local%20development-7c3aed)

**CypherNex** is an AI-powered digital threat intelligence and investigation platform that brings public threat feeds, document analysis, indicator extraction, relationship discovery, and evidence-grounded AI investigation into one application.

It is designed to help cybersecurity analysts explore threat intelligence evidence, trace connections between documents and indicators, and investigate potentially related activity through an interactive interface.

### What it brings together

- **Threat intelligence ingestion** from URLhaus, MalwareBazaar, Feodo Tracker, and SSLBL.
- **Indicator extraction and correlation** across IP addresses, domains, URLs, and file hashes.
- **Relationship visualization** for exploring document-to-indicator connections and potential links.
- **RAG-powered investigation** using indexed document content and retrieved evidence.
- **AI-assisted analysis** through a modular LLM integration.
- **Evaluation and experiment tracking** with retrieval metrics, DVC, and MLflow.

### Architecture at a glance

The application uses a React and TypeScript frontend, a Python FastAPI backend, PostgreSQL for persistent storage, Ollama with BGE-M3 for local embedding generation, and Groq for LLM-powered analysis.

### Project status

CypherNex is currently intended to be run locally. It does not have a publicly hosted demo at this time. Follow the [Getting Started](#getting-started) instructions to configure and run the application in your own environment.

This repository documents the implementation, architecture, setup process, evaluation approach, and areas for future improvement. The sections below retain the technical details needed to understand and explore the project.

---

# Table of Contents

- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Threat Intelligence Sources](#threat-intelligence-sources)
- [Threat Intelligence Relationship Graph](#threat-intelligence-relationship-graph)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Getting Started](#getting-started)
- [Document Upload and Processing](#document-upload-and-processing)
- [Threat Intelligence Ingestion](#threat-intelligence-ingestion)
- [Indicator Extraction](#indicator-extraction)
- [Relationship Analysis](#relationship-analysis)
- [Retrieval-Augmented Generation](#retrieval-augmented-generation)
- [AI-Powered Investigation](#ai-powered-investigation)
- [Risk Assessment](#risk-assessment)
- [API Overview](#api-overview)
- [Evaluation and Experiment Tracking](#evaluation-and-experiment-tracking)
- [DVC Integration](#dvc-integration)
- [MLflow Integration](#mlflow-integration)
- [Docker Deployment](#docker-deployment)
- [Database and Data Management](#database-and-data-management)
- [Testing and Quality Assurance](#testing-and-quality-assurance)
- [Limitations and Future Improvements](#limitations-and-future-improvements)
- [Security Considerations](#security-considerations)
- [Contributing](#contributing)
- [Author](#author)
- [License](#license)

---

# Key Features

## 1. Threat Intelligence Ingestion

CypherNex integrates with multiple public threat intelligence sources:

- URLhaus
- MalwareBazaar
- Feodo Tracker
- SSLBL

The ingestion layer retrieves and normalizes threat intelligence records, handles duplicates, and stores documents and indicators in PostgreSQL.

## 2. Document Management

- Upload threat intelligence documents.
- Process and extract document content.
- Extract indicators from uploaded documents.
- Store document metadata.
- Associate extracted indicators with their source documents.
- Generate document chunks for RAG indexing.
- View document-specific threat relationships.

## 3. Indicator Extraction

The platform supports extraction and storage of:

- IPv4 addresses
- Hostnames and domains
- URLs
- MD5 hashes
- SHA1 hashes
- SHA256 hashes

## 4. Threat Relationship Analysis

- Document-to-indicator associations.
- Shared-indicator relationship discovery.
- Shared metadata analysis.
- Shared reporter analysis.
- URL-path similarity analysis.
- Temporal proximity analysis.
- Global threat intelligence graph.
- Document-specific relationship graph.

## 5. AI-Powered Investigation

- Retrieval-based investigation context.
- LLM-powered threat intelligence analysis.
- Evidence-grounded investigation responses.
- Modular LLM provider architecture.
- Source-aware investigation workflow.

## 6. Retrieval-Augmented Generation

- Document chunking.
- Local embedding generation using BGE-M3.
- Embedding storage in PostgreSQL.
- Similarity-based retrieval.
- Retrieved evidence supplied as context to the LLM.

## 7. Evaluation and Experiment Tracking

- Precision@K.
- Recall@K.
- Mean Reciprocal Rank.
- Retrieval latency.
- DVC-based evaluation workflow.
- MLflow experiment tracking.

## 8. Interactive Frontend

- Threat intelligence dashboard.
- Document upload and management.
- Indicator visualization.
- Interactive global threat graph.
- Document-specific graph visualization.
- Investigation interface.
- Evidence and relationship exploration.

---

# System Architecture

CypherNex follows a modular architecture. The frontend communicates with the FastAPI backend, which coordinates ingestion, document processing, indicator extraction, relationship analysis, retrieval, and AI-powered investigation.

PostgreSQL stores persistent application data. Ollama generates local embeddings, Groq provides LLM-powered analysis, and MLflow tracks relevant experiments.

## System Architecture Diagram

```mermaid
flowchart TB
    USER(["Cybersecurity Analyst"])

    subgraph FRONTEND["PRESENTATION LAYER"]
        UI["React + TypeScript"]
        DASH["Threat Intelligence Dashboard"]
        DOCUI["Document Management"]
        GRAPHUI["Interactive Threat Graph"]
        INVESTUI["AI Investigation Interface"]
    end

    subgraph SOURCES["THREAT INTELLIGENCE SOURCES"]
        URLHAUS["URLhaus"]
        MB["MalwareBazaar"]
        FEODO["Feodo Tracker"]
        SSLBL["SSLBL"]
    end

    subgraph BACKEND["APPLICATION LAYER - FASTAPI"]
        API["REST API"]
        INGEST["Threat Intelligence Ingestion"]
        DOCS["Document Processing"]
        EXTRACT["Indicator Extraction"]
        REL["Relationship Analysis"]
        INVEST["Investigation Workflow"]
        RETRIEVE["RAG Retrieval"]
        ANALYSIS["Evidence-Based LLM Analysis"]
    end

    subgraph AISERVICES["AI SERVICES"]
        OLLAMA["Ollama - BGE-M3"]
        GROQ["Groq - LLM Provider"]
    end

    subgraph STORAGE["DATA AND EXPERIMENT STORAGE"]
        DB[("PostgreSQL")]
        CHUNKS["Document Chunks and Embeddings"]
        MLFLOW["MLflow"]
        DVC["DVC"]
    end

    USER --> UI
    UI --> DASH
    UI --> DOCUI
    UI --> GRAPHUI
    UI --> INVESTUI

    DASH --> API
    DOCUI --> API
    GRAPHUI --> REL
    INVESTUI --> INVEST

    URLHAUS --> INGEST
    MB --> INGEST
    FEODO --> INGEST
    SSLBL --> INGEST

    API --> INGEST
    API --> DOCS
    DOCS --> EXTRACT
    EXTRACT --> REL
    INVEST --> RETRIEVE
    RETRIEVE --> ANALYSIS

    INGEST --> DB
    DOCS --> DB
    EXTRACT --> DB
    REL --> DB
    RETRIEVE --> DB

    DOCS --> OLLAMA
    OLLAMA --> CHUNKS
    CHUNKS --> DB
    ANALYSIS --> GROQ

    INVEST --> MLFLOW
    RETRIEVE --> MLFLOW
    DVC --> MLFLOW

    classDef user fill:#172554,stroke:#60A5FA,color:#FFFFFF,stroke-width:2px
    classDef frontend fill:#164E63,stroke:#22D3EE,color:#FFFFFF,stroke-width:2px
    classDef backend fill:#312E81,stroke:#A5B4FC,color:#FFFFFF,stroke-width:2px
    classDef source fill:#14532D,stroke:#4ADE80,color:#FFFFFF,stroke-width:2px
    classDef ai fill:#713F12,stroke:#FBBF24,color:#FFFFFF,stroke-width:2px
    classDef storage fill:#581C87,stroke:#C084FC,color:#FFFFFF,stroke-width:2px

    class USER user
    class UI,DASH,DOCUI,GRAPHUI,INVESTUI frontend
    class API,INGEST,DOCS,EXTRACT,REL,RETRIEVE,INVEST,ANALYSIS backend
    class URLHAUS,MB,FEODO,SSLBL source
    class OLLAMA,GROQ ai
    class DB,CHUNKS,MLFLOW,DVC storage
```

## Main Data Flow

1. Public threat intelligence sources provide threat records.
2. Ingestion services retrieve and normalize source data.
3. Documents and indicators are persisted in PostgreSQL.
4. Uploaded documents are processed and indicators are extracted.
5. Document content is divided into chunks.
6. BGE-M3 generates embeddings through Ollama.
7. The relationship service identifies connections between documents and indicators.
8. The retrieval service searches indexed document chunks.
9. Retrieved context is passed to the investigation workflow.
10. Groq performs LLM-powered analysis.
11. Investigation results and available supporting evidence are returned through the API.
12. The frontend displays threat intelligence, investigation results, and relationship graphs.

---

# Threat Intelligence Sources

CypherNex integrates with four public threat intelligence sources.

| Source | Description | Data Focus |
|---|---|---|
| [URLhaus](https://urlhaus.abuse.ch/) | Malware distribution URL intelligence | Malicious URLs |
| [MalwareBazaar](https://bazaar.abuse.ch/) | Malware sample intelligence | Malware hashes and sample metadata |
| [Feodo Tracker](https://feodotracker.abuse.ch/) | Botnet command-and-control intelligence | IP addresses and C2 infrastructure |
| [SSLBL](https://sslbl.abuse.ch/) | SSL-based malicious infrastructure intelligence | SSL certificate fingerprints |

These sources provide complementary intelligence that is normalized into a common application data model.

## Ingestion Data Snapshot

The following database counts were recorded during project verification in November 2026.

| Source | Documents |
|---|---:|
| URLhaus | 70 |
| MalwareBazaar | 206 |
| Feodo Tracker | 5 |
| SSLBL | 11,349 |
| **Total** | **11,630** |

## Indicator Distribution

| Indicator Type | Count |
|---|---:|
| Hostname | 4 |
| IP address | 59 |
| MD5 | 206 |
| SHA1 | 11,555 |
| SHA256 | 206 |
| URL | 70 |
| **Total** | **12,100** |

The recorded database also contained **12,112 document-indicator associations**.

These values represent a historical project data snapshot and may change as new records are ingested.

---

# Threat Intelligence Relationship Graph

The relationship graph is one of the central visualization features of CypherNex.

It allows analysts to explore how threat intelligence documents connect to observed indicators and how indicators may appear across multiple documents.

The graph uses a document-and-indicator structure rather than treating every shared attribute as proof of attribution.

## Application Graph Design

The graph visualization in the application uses a force-directed layout with React Flow.

Its visual design includes:

- Circular document and indicator nodes.
- Organized node placement.
- Curved connections between related nodes.
- Category-specific indicator colors.
- Visually emphasized explicit relationships.
- A graph minimap.
- Interactive node selection and document/indicator details.
- Relationship information and a visual legend.

The README diagram below represents the same document-indicator graph structure and category color scheme. It is a static representation; the application provides the interactive force-directed visualization.

## Graph Visualization

```mermaid
flowchart LR
    subgraph DOCUMENTS["DOCUMENT NODES"]
        direction TB
        D1(("Document A"))
        D2(("Document B"))
        D3(("Document C"))
    end

    subgraph INDICATORS["INDICATOR NODES"]
        direction TB
        IP(("IP Address"))
        HOST(("Hostname"))
        URL(("URL"))
        SHA256(("SHA256"))
        SHA1(("SHA1"))
        MD5(("MD5"))
    end

    D1 --- IP
    D1 --- SHA256
    D1 --- HOST

    D2 --- SHA256
    D2 --- URL
    D2 --- SHA1

    D3 --- IP
    D3 --- MD5
    D3 --- HOST

    D1 === SHA256
    D2 === SHA256

    classDef document fill:#172554,stroke:#60A5FA,color:#FFFFFF,stroke-width:2px
    classDef ip fill:#7C2D12,stroke:#FB923C,color:#FFFFFF,stroke-width:2px
    classDef hostname fill:#581C87,stroke:#C084FC,color:#FFFFFF,stroke-width:2px
    classDef url fill:#164E63,stroke:#22D3EE,color:#FFFFFF,stroke-width:2px
    classDef sha256 fill:#881337,stroke:#FDA4AF,color:#FFFFFF,stroke-width:2px
    classDef sha1 fill:#78350F,stroke:#FBBF24,color:#FFFFFF,stroke-width:2px
    classDef md5 fill:#312E81,stroke:#818CF8,color:#FFFFFF,stroke-width:2px

    class D1,D2,D3 document
    class IP ip
    class HOST hostname
    class URL url
    class SHA256 sha256
    class SHA1 sha1
    class MD5 md5

    linkStyle 0,1,2,3,4,5,6,7,8 stroke:#64748B,stroke-width:1.5px
    linkStyle 9,10 stroke:#F43F5E,stroke-width:3px
```

**Graph legend**

| Graph Element | Application Color | Meaning |
|---|---|---|
| Document | Dark blue | Threat intelligence document |
| IP address | Orange | IP indicator |
| Hostname / Domain | Purple | Hostname or domain indicator |
| URL | Cyan | URL indicator |
| SHA256 | Rose | SHA256 hash |
| SHA1 | Amber | SHA1 hash |
| MD5 | Indigo | MD5 hash |
| Standard edge | Neutral | Document-indicator association |
| Emphasized edge | Highlighted | Explicit relationship |

The emphasized connection in the diagram is illustrative. Actual edge styling in the application is determined by the relationship data returned by the backend.

## Graph Data Model

### Document Nodes

Represent source records and uploaded threat intelligence documents.

### Indicator Nodes

Represent observed cybersecurity indicators:

- IP addresses
- Hostnames and domains
- URLs
- MD5 hashes
- SHA1 hashes
- SHA256 hashes

### Document-Indicator Associations

Represent the direct association between a document and an indicator observed in that document.

### Explicit Relationships

Represent relationships recorded as explicit evidence between entities.

### Discovered Relationships

Represent potential connections identified by the relationship analysis service.

## Relationship Evidence Types

| Evidence Type | Description |
|---|---|
| Shared indicator | Documents contain the same indicator |
| Shared tag | Documents share metadata tags |
| Shared reporter | Documents share a reporting source or reporter |
| URL path | Documents contain matching URL path information |
| Temporal proximity | Documents have observations within a defined time window |

## Evidence Strength Configuration

The relationship service uses configured evidence-strength weights to prioritize different types of evidence.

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

These values are configured evidence-strength weights. They are not probabilities, confidence percentages, or threat-actor attribution scores.

A shared indicator or metadata attribute does not independently prove common ownership, common infrastructure, campaign membership, or threat-actor attribution.

## Graph Views

CypherNex provides two primary graph views:

**Global Threat Intelligence Graph**

Provides an overview of stored documents, indicators, and available relationships.

**Document-Specific Graph**

Displays the indicators and relationships associated with an individual uploaded document.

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
| Active LLM Model | `openai/gpt-oss-20b` |
| Embedding Storage | PostgreSQL JSONB |
| Experiment Tracking | MLflow |
| Evaluation Versioning | DVC |
| Containerization | Docker and Docker Compose |

## LLM Configuration

CypherNex uses a modular LLM provider architecture.

The active provider is Groq, configured with:

```env
GROQ_MODEL=openai/gpt-oss-20b
```

Provider abstraction separates the LLM integration from the main investigation workflow.

## Embedding Configuration

BGE-M3 is used for local embedding generation through Ollama.

```env
EMBEDDING_MODEL=bge-m3
```

Generated embeddings are associated with document chunks and stored in PostgreSQL JSONB.

---

# Repository Structure

The repository is organized into frontend, backend, infrastructure, and evaluation components.

```text
cyphernex-threat-intelligence/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── ingestion/
│   │   │       ├── documents.py
│   │   │       ├── graph.py
│   │   │       └── ...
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

This is the high-level repository organization. Individual modules and files may vary as the project evolves.

---

# Getting Started

## Prerequisites

Install the following:

- Git
- Python 3.12
- Node.js and npm
- Docker Desktop
- Docker Compose
- Ollama

The backend Docker image uses Python 3.12. Docker Compose requires the root `.env` file for the PostgreSQL password and `backend/.env` for application settings.

## 1. Clone the Repository

```powershell
git clone <YOUR_REPOSITORY_URL>
cd cyphernex-threat-intelligence
```

Replace `<YOUR_REPOSITORY_URL>` with the actual repository URL.

## 2. Configure Environment Variables

Create both local environment files:

```powershell
Copy-Item .env.example .env
Copy-Item backend/.env.example backend/.env
```

Set a strong, URL-safe `POSTGRES_PASSWORD` in the root `.env` file before starting Docker Compose. The backend container receives its database connection string from Compose and connects to the `db` service. For running the backend directly on your host, configure `DATABASE_URL` in `backend/.env` to use `localhost` and the same PostgreSQL credentials.

Example:

```env
GROQ_MODEL=openai/gpt-oss-20b
EMBEDDING_MODEL=bge-m3
```

Add your own Groq API key and other required environment values.

Never commit API keys or secrets to version control.

## 3. Install the Embedding Model

Start Ollama and download BGE-M3:

```powershell
ollama pull bge-m3
```

Verify the model:

```powershell
ollama list
```

When the backend runs inside Docker Desktop on Windows, Ollama can be reached using:

```text
http://host.docker.internal:11434
```

Configure the embedding service URL accordingly.

## 4. Start the Application

Build and start the services:

```powershell
docker compose up -d --build
```

Check the service status:

```powershell
docker compose ps
```

View backend logs:

```powershell
docker compose logs -f backend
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

The actual host ports depend on the Docker Compose configuration.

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

The document-specific graph visualizes indicators and recorded relationships associated with an individual document.

---

# Threat Intelligence Ingestion

CypherNex integrates with four public threat intelligence sources.

| Integration | Purpose |
|---|---|
| URLhaus | Malicious URL intelligence |
| MalwareBazaar | Malware sample and hash intelligence |
| Feodo Tracker | Botnet C2 infrastructure intelligence |
| SSLBL | SSL certificate and malicious infrastructure intelligence |

The ingestion services retrieve records, normalize data, handle existing records, and persist documents, indicators, and associations.

## Ingestion API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/ingestion/urlhaus` | Ingest URLhaus records |
| POST | `/api/ingestion/malwarebazaar` | Ingest MalwareBazaar records |
| POST | `/api/ingestion/feodo-tracker` | Ingest Feodo Tracker records |
| POST | `/api/ingestion/sslbl` | Ingest SSLBL records |

Duplicate handling helps avoid repeatedly creating the same source records.

---

# Indicator Extraction

The indicator extraction service identifies relevant cybersecurity observables from processed documents.

Supported indicator categories include:

| Category | Description |
|---|---|
| IP address | IPv4 indicators |
| Hostname / Domain | Hostnames and domain names |
| URL | HTTP and HTTPS URLs |
| MD5 | 32-character hexadecimal hashes |
| SHA1 | 40-character hexadecimal hashes |
| SHA256 | 64-character hexadecimal hashes |

Extracted indicators are persisted and associated with their originating documents.

The extraction process should distinguish actual observed indicators from ordinary text, report references, software names, and other false positives.

---

# Relationship Analysis

The relationship service analyzes stored document and indicator associations to identify potential connections.

Its analysis includes:

- Shared indicators.
- Shared metadata tags.
- Shared reporters.
- URL path similarities.
- Temporal proximity.

The service uses configured evidence-strength weights to prioritize different relationship types.

Stronger technical matches, such as matching cryptographic hashes, are weighted more heavily than contextual similarities such as shared tags or reporter information.

Relationship discovery is evidence correlation. It should not be interpreted as definitive attribution or proof of common ownership.

---

# Retrieval-Augmented Generation

CypherNex uses Retrieval-Augmented Generation (RAG) to provide relevant document context to the AI investigation workflow.

Instead of relying only on the LLM's internal knowledge, the system retrieves relevant information from indexed threat intelligence documents.

## RAG Architecture

```mermaid
flowchart TB
    QUERY["Investigation Query"]
    EMBED["Generate Query Embedding"]
    RETRIEVE["Similarity-Based Retrieval"]
    CHUNKS[("Indexed Document Chunks")]
    CONTEXT["Retrieved Evidence Context"]
    LLM["LLM Analysis"]
    RESULT["Investigation Response"]

    QUERY --> EMBED
    EMBED --> RETRIEVE
    CHUNKS --> RETRIEVE
    RETRIEVE --> CONTEXT
    CONTEXT --> LLM
    QUERY --> LLM
    LLM --> RESULT

    classDef input fill:#164E63,stroke:#22D3EE,color:#FFFFFF
    classDef process fill:#312E81,stroke:#A5B4FC,color:#FFFFFF
    classDef storage fill:#581C87,stroke:#C084FC,color:#FFFFFF
    classDef output fill:#14532D,stroke:#4ADE80,color:#FFFFFF

    class QUERY input
    class EMBED,RETRIEVE,CONTEXT,LLM process
    class CHUNKS storage
    class RESULT output
```

## Embedding Generation

The project uses:

- Model: BGE-M3
- Runtime: Ollama
- Storage: PostgreSQL JSONB

The embedding process converts document chunks into numerical vectors that can be compared during retrieval.

## Retrieval Workflow

1. The investigation query is converted into an embedding.
2. The retrieval service compares the query against indexed document chunk embeddings.
3. Relevant chunks are selected.
4. Retrieved content is assembled into investigation context.
5. The LLM analyzes the query using the supplied context.
6. The response is returned with available supporting evidence.

The current implementation stores embedding vectors in PostgreSQL JSONB. A dedicated pgvector-based retrieval implementation remains a potential future improvement.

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

The LLM provider abstraction allows different supported providers to be integrated without redesigning the entire investigation workflow.

AI-generated findings should be reviewed against their underlying evidence before operational decisions are made.

---

# Risk Assessment

CypherNex uses indicator types and relationship evidence to support threat investigation and prioritization.

Evidence-strength weights help differentiate direct technical matches from weaker contextual similarities.

Examples of stronger evidence include matching cryptographic hashes, IP addresses, and URLs.

Examples of weaker contextual evidence include shared tags, reporter information, URL path similarity, and temporal proximity.

These signals can help analysts prioritize investigation leads. They should not be interpreted as proof of malicious activity, common ownership, or threat-actor attribution.

Risk assessment should consider the original source, observation context, data quality, and corroborating evidence.

---

# API Overview

CypherNex exposes backend functionality through REST API endpoints.

Interactive API documentation:

```text
http://localhost:8000/docs
```

OpenAPI specification:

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

## Graph Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/graph/` | Retrieve the global graph |
| GET | `/api/graph/documents/{document_id}` | Retrieve a document-specific graph |
| POST | `/api/graph/discover` | Run relationship discovery |

## Ingestion Endpoints

| Method | Endpoint |
|---|---|
| POST | `/api/ingestion/urlhaus` |
| POST | `/api/ingestion/malwarebazaar` |
| POST | `/api/ingestion/feodo-tracker` |
| POST | `/api/ingestion/sslbl` |

For exact request parameters, response schemas, and additional routes, refer to the running OpenAPI documentation.

---

# Evaluation and Experiment Tracking

CypherNex evaluates retrieval quality using standard information retrieval metrics.

The evaluation workflow includes:

- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)
- Retrieval latency

These metrics help measure the relevance and effectiveness of retrieved document chunks.

## Recorded Evaluation Snapshot

The following values represent a recorded evaluation run.

| Metric | Recorded Value |
|---|---:|
| K | 5 |
| Precision@5 | 0.20 |
| Recall@5 | 0.60 |
| MRR | 0.60 |
| Retrieval Latency | 5786.74 ms |

These values are baseline measurements from a recorded run, not guaranteed performance values for every query or environment.

---

# DVC Integration

CypherNex uses DVC to support reproducible evaluation workflows.

The configured RAG evaluation parameter includes:

```yaml
rag_evaluation:
  k: 5
```

DVC supports tracking evaluation inputs, parameters, and related artifacts so that evaluation runs can be reproduced and compared.

---

# MLflow Integration

CypherNex integrates MLflow for experiment and execution tracking.

MLflow runs as a Docker-managed service.

The backend tracking URI is:

```env
MLFLOW_TRACKING_URI=http://mlflow:5000
```

The configured experiment is:

```text
cyphernex-rag-evaluation
```

Relevant investigation and retrieval execution tracking includes:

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

Docker Compose manages the primary application services.

| Service | Responsibility |
|---|---|
| Backend | FastAPI application |
| Frontend | React application |
| Database | PostgreSQL |
| MLflow | Experiment tracking |

## Common Commands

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

Restart backend:

```powershell
docker compose restart backend
```

Stop services:

```powershell
docker compose down
```

The normal `docker compose down` command preserves named volumes. Avoid using `docker compose down -v` unless deletion of persistent database and application data is explicitly intended.

---

# Database and Data Management

PostgreSQL is the primary persistent storage layer.

The database stores the platform's core entities.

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

SQLAlchemy is used for database interaction.

The current embedding implementation stores vector data in PostgreSQL JSONB rather than a dedicated pgvector column.

---

# Testing and Quality Assurance

Testing and verification should cover the major application components.

## Backend

- API health endpoint.
- Document upload and processing.
- Threat intelligence ingestion.
- Indicator extraction.
- Database persistence.
- Graph retrieval.
- Relationship discovery.
- Investigation workflow.
- RAG retrieval and evaluation.

## Frontend

- Dashboard loading.
- Document upload.
- Document list and details.
- Global threat graph.
- Document-specific graph.
- Graph node and edge interactions.
- Investigation interface.
- API error handling.

## Infrastructure

- Docker Compose service health.
- PostgreSQL connectivity.
- Ollama embedding service connectivity.
- Groq provider configuration.
- MLflow tracking availability.

## Useful Verification Commands

Check services:

```powershell
docker compose ps
```

Inspect backend logs:

```powershell
docker compose logs --tail=100 backend
```

Verify backend health:

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/health"
```

Inspect API routes:

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/openapi.json"
```

Run backend and frontend tests according to their respective project configurations.

---

# Limitations and Future Improvements

CypherNex provides an extensible foundation for threat intelligence ingestion and AI-assisted investigation. Several areas can be improved further.

## 1. Dedicated Vector Database Integration

- Migrate JSONB embedding storage to PostgreSQL pgvector.
- Improve scalable vector similarity retrieval.
- Optimize retrieval performance.

## 2. Advanced Relationship Analysis

- Improve relationship discovery performance.
- Add configurable relationship thresholds.
- Introduce stronger evidence validation.
- Improve graph filtering and exploration.
- Improve large graph rendering.

## 3. Additional Threat Intelligence Sources

- Integrate additional reputable public feeds.
- Support more source formats.
- Improve source normalization.

## 4. Advanced Investigation

- Improve multi-document reasoning.
- Strengthen evidence-grounded responses.
- Improve citation coverage.
- Improve investigation explainability.

## 5. Evaluation Improvements

- Expand the evaluation dataset.
- Add more retrieval metrics.
- Compare embedding configurations.
- Track model performance across experiments.

## 6. Graph Visualization

- Improve large graph rendering.
- Add filtering by indicator type and relationship type.
- Improve graph clustering and navigation.
- Improve graph layout and performance.

## 7. Security and Access Control

- Add authentication.
- Introduce role-based access control.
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
- Apply appropriate access controls before exposing the application beyond a trusted development environment.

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
AI Engineer

- [GitHub](https://github.com/farhannaeem00)
- [LinkedIn](https://www.linkedin.com/in/farhan-naeem-297bb1373/)

**Project:** CypherNex – AI-Powered Digital Threat Intelligence and Investigation Assistant

Designed and implemented independently as an internship project.

---

# License

This project is developed as part of an internship assignment.

Add an appropriate open-source license before distributing the repository publicly.

---

**CypherNex — Turning Threat Intelligence into Investigative Evidence.**
