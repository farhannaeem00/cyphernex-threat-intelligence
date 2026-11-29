# CypherNex
### AI-Powered Digital Threat Intelligence and Investigation Assistant

<p align="center">
  <strong>Turn threat intelligence data into searchable evidence, connected investigations, and source-backed security insights.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react" alt="React">
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker" alt="Docker">
  <img src="https://img.shields.io/badge/MLflow-Experiment%20Tracking-0194E2" alt="MLflow">
  <img src="https://img.shields.io/badge/DVC-Reproducible%20Evaluation-945DD6" alt="DVC">
</p>

---

## Overview

**CypherNex** is an AI-powered digital threat intelligence and investigation platform designed to help security analysts collect, search, investigate, correlate, and understand cybersecurity threat data.

The platform combines real-world threat intelligence ingestion, document and indicator management, Retrieval-Augmented Generation (RAG), semantic search, relationship analysis, risk assessment, and source-backed AI-generated investigation reports.

CypherNex integrates multiple publicly available threat intelligence sources and organizes their records into a searchable evidence repository. Analysts can investigate individual records, explore relationships between documents and indicators, and use AI-assisted analysis to understand potential connections across collected intelligence.

Rather than presenting isolated indicators, CypherNex provides an investigation-oriented environment where evidence, source provenance, and analytical relationships can be examined together.

A key design principle is the distinction between **observed evidence, analytical inference, and confirmed facts**. Shared indicators, infrastructure, metadata, or temporal proximity can suggest relationships, but they do not independently establish threat-actor attribution, common ownership, or system compromise.

## Key Features

### 1. Multi-Source Threat Intelligence Ingestion

CypherNex integrates four public threat intelligence feeds:

- **URLhaus:** Collects malicious URL intelligence and associated information.
- **MalwareBazaar:** Collects malware sample intelligence and file-related indicators.
- **Feodo Tracker:** Collects information about botnet command-and-control infrastructure.
- **SSLBL:** Collects information about malicious SSL certificates and associated indicators.

The ingestion system supports:

- Retrieving records from external threat intelligence sources.
- Validating and normalizing incoming records.
- Extracting supported indicators such as IP addresses, URLs, hostnames, and file hashes.
- Storing source documents and provenance information.
- Maintaining document-to-indicator associations.
- Avoiding duplicate records through deduplication.
- Tracking ingestion results, including created, skipped, and invalid records.

### 2. Searchable Threat Intelligence Dashboard

The application provides a centralized interface for exploring collected threat intelligence.

Key capabilities include:

- Searching ingested threat intelligence documents.
- Exploring indicators and their associated records.
- Viewing document details and source information.
- Accessing investigation and threat analysis features.
- Reviewing uploaded documents and their extracted indicators.
- Navigating between document information and graph visualizations.

### 3. Document Upload and Indicator Extraction

CypherNex supports document-based threat intelligence analysis in addition to external feed ingestion.

The document workflow supports:

- Uploading investigation documents.
- Processing document content for analysis.
- Extracting supported threat indicators.
- Associating extracted indicators with their source documents.
- Indexing document content for retrieval.
- Identifying relationships between extracted indicators and other stored intelligence.

Extracted indicators should be interpreted in the context of their source documents. A technical string appearing in a report does not automatically establish that it is malicious or associated with a specific threat actor.

### 4. AI-Assisted Investigations

CypherNex provides natural-language investigation capabilities using a Retrieval-Augmented Generation architecture.

The investigation workflow supports:

- Submitting natural-language investigation queries.
- Retrieving relevant threat intelligence evidence.
- Using semantic and lexical relevance to identify useful records.
- Analyzing potential relationships across retrieved documents.
- Generating structured investigation reports.
- Including supporting source references in investigation output.
- Preserving investigation history for later review.

The language model operates through a modular provider architecture, allowing the LLM provider to be configured independently of the retrieval and investigation services.

### 5. Interactive Threat Relationship Graph

CypherNex provides interactive graph visualizations for exploring connections between threat intelligence documents and indicators.

The graph functionality includes:

- A global threat intelligence graph.
- Uploaded-document-specific graph visualizations.
- Document and indicator nodes.
- Document-to-indicator associations.
- Potential cross-document relationships.
- Visual differentiation between indicator categories.
- Interactive graph exploration.
- Relationship legends and evidence context.

The global graph provides a broader view of the collected intelligence repository, while the document-specific graph helps analysts inspect the indicators and relationships associated with an individual uploaded document.

Supported relationship categories include:

- Shared IP addresses.
- Shared hostnames and domains.
- Shared URLs.
- Matching file hashes.
- Shared reporters.
- Shared threat tags.
- Shared URL paths.
- Temporal proximity between records.

Relationships represent analytical observations and investigative leads. They should not automatically be interpreted as proof of common ownership, infrastructure control, compromise, or malicious attribution.

### 6. Risk Assessment

CypherNex provides risk assessment capabilities using available threat intelligence information and rule-based analysis.

The risk assessment workflow supports:

- Evaluating available indicators and threat intelligence context.
- Categorizing findings into risk levels.
- Presenting supporting information for analyst review.
- Helping prioritize records for further investigation.

Risk classifications are intended for security triage and investigation support. They are not independently verified probabilities or proof of compromise.

### 7. Source-Backed Investigation Reports

CypherNex is designed to produce structured investigation reports grounded in retrieved threat intelligence evidence.

Report capabilities include:

- Structured investigation findings.
- Relevant document and indicator references.
- Source URLs and provenance information.
- Supporting evidence for analytical conclusions.
- Separation of observed facts and inferred relationships.
- Investigation history for subsequent review.

The purpose of source-backed reporting is to make AI-assisted analysis more transparent and easier to verify against original intelligence records.

### 8. RAG Evaluation and Experiment Tracking

CypherNex incorporates evaluation and experiment tracking for its retrieval pipeline.

The evaluation infrastructure supports:

- Retrieval evaluation using a labelled dataset.
- Precision@K measurement.
- Recall@K measurement.
- Mean Reciprocal Rank (MRR).
- Retrieval latency measurement.
- Experiment tracking through MLflow.
- Reproducible evaluation workflows through DVC.

---

## System Architecture

CypherNex follows a modular, service-oriented architecture integrating a React frontend, FastAPI backend, PostgreSQL database, threat intelligence ingestion services, RAG pipeline, relationship analysis, and MLflow/DVC evaluation infrastructure.

The following diagram illustrates the complete high-level architecture and the interactions between its major components.

### Architecture Diagram

```mermaid
flowchart TB

    Analyst(["Security Analyst"])

    subgraph Frontend["Presentation Layer"]
        UI["React + TypeScript Dashboard"]
        Upload["Document Upload Interface"]
        SearchUI["Search and Investigation Interface"]
        GraphUI["Interactive Threat Graph"]
    end

    subgraph Backend["Application Layer - FastAPI"]
        API["REST API"]
        Ingestion["Threat Intelligence Ingestion"]
        Processing["Document Processing and Indicator Extraction"]
        Search["Search and Retrieval Service"]
        Investigation["AI Investigation Service"]
        Correlation["Relationship Analysis"]
        Risk["Risk Assessment"]
    end

    subgraph Sources["External Threat Intelligence Sources"]
        URLhaus["URLhaus"]
        MalwareBazaar["MalwareBazaar"]
        Feodo["Feodo Tracker"]
        SSLBL["SSLBL"]
    end

    subgraph Storage["Data Layer"]
        DB[("PostgreSQL")]
        Documents["Documents"]
        Indicators["Indicators"]
        Associations["Document-Indicator Associations"]
        Chunks["Document Chunks and Embeddings"]
        Findings["Findings and Citations"]
        Relationships["Relationships"]
    end

    subgraph RAG["RAG and AI Layer"]
        Embedding["Ollama - BGE-M3"]
        Retrieval["Semantic and Lexical Retrieval"]
        LLM["Configurable LLM Provider"]
        Report["Source-Backed Investigation Report"]
    end

    subgraph Evaluation["Evaluation and Monitoring"]
        DVC["DVC Evaluation Pipeline"]
        MLflow["MLflow Tracking"]
    end

    Analyst --> UI
    UI --> API
    Upload --> API
    SearchUI --> API
    GraphUI --> API

    API --> Ingestion
    API --> Processing
    API --> Search
    API --> Investigation
    API --> Correlation
    API --> Risk

    URLhaus --> Ingestion
    MalwareBazaar --> Ingestion
    Feodo --> Ingestion
    SSLBL --> Ingestion

    Ingestion --> DB
    Processing --> DB

    DB --> Documents
    DB --> Indicators
    DB --> Associations
    DB --> Chunks
    DB --> Findings
    DB --> Relationships

    Documents --> Embedding
    Embedding --> Chunks

    Search --> Retrieval
    Chunks --> Retrieval
    Retrieval --> Investigation

    Investigation --> LLM
    LLM --> Report

    Correlation --> Relationships
    Risk --> Findings

    Investigation --> MLflow
    Retrieval --> MLflow
    DVC --> MLflow
```

### Architecture Components

| Component | Responsibility |
|---|---|
| React + TypeScript | User interface and investigation dashboard |
| FastAPI | REST API and application orchestration |
| PostgreSQL | Structured threat intelligence and investigation storage |
| Threat Intelligence Integrations | Collect records from external intelligence feeds |
| Document Processing | Process uploaded documents and extract indicators |
| RAG Pipeline | Retrieve relevant evidence for investigations |
| BGE-M3 Embedding Service | Generate semantic representations of documents and queries |
| Embedding Storage | Persist document chunk embeddings for retrieval |
| LLM Provider | AI-assisted investigation and report generation |
| Relationship Analysis | Identify potential connections across intelligence records |
| Risk Assessment | Rule-based threat risk triage |
| MLflow | Experiment tracking and evaluation metrics |
| DVC | Reproducible evaluation pipeline management |

### Data Flow

1. Threat intelligence records are collected from URLhaus, MalwareBazaar, Feodo Tracker, and SSLBL.
2. The ingestion services validate, normalize, and process incoming records.
3. Documents and supported indicators are stored in PostgreSQL.
4. Document-to-indicator associations preserve the relationship between source records and extracted indicators.
5. Uploaded documents can be processed for indicator extraction and indexing.
6. Document content is divided into chunks and processed by the embedding service.
7. Embeddings are stored for use by the retrieval pipeline.
8. Analysts submit searches and investigation queries through the React dashboard.
9. FastAPI coordinates evidence retrieval and application services.
10. Relevant evidence is passed to the AI investigation service.
11. The configured LLM generates an analytical response grounded in retrieved context.
12. Relationship analysis and risk assessment provide additional investigative context.
13. Evaluation experiments and metrics are tracked through MLflow and DVC.

---

## Threat Intelligence Relationship Graph

The relationship graph is a core investigation feature of CypherNex. It represents collected documents and indicators as connected entities, allowing analysts to explore how threat intelligence records relate to one another.

### Conceptual Relationship Diagram

The following diagram illustrates the relationship structure used to understand connections between documents and indicators.

```mermaid
flowchart LR

    D1(["Document A"])
    D2(["Document B"])
    D3(["Document C"])

    IP1(["IP Address"])
    SHA1(["SHA256 Hash"])
    URL1(["Malicious URL"])
    HOST(["Hostname"])

    D1 -->|"References"| IP1
    D1 -->|"References"| SHA1
    D1 -->|"References"| URL1

    D2 -->|"References"| IP1
    D2 -->|"References"| HOST

    D3 -->|"References"| SHA1
    D3 -->|"References"| HOST

    IP1 -.->|"Shared Indicator"| D2
    SHA1 -.->|"Shared Indicator"| D3
    HOST -.->|"Shared Indicator"| D3
```

<sub>Conceptual illustration: the document and indicator names are illustrative entities, not actual threat intelligence records.</sub>

### Graph Entity Types

| Entity | Description |
|---|---|
| Document | A collected feed record or uploaded intelligence document |
| IP Address | An extracted IPv4 or IPv6 indicator |
| Hostname | A hostname or domain extracted from intelligence |
| URL | A URL associated with a threat intelligence record |
| MD5 | An MD5 file hash |
| SHA1 | A SHA1 file hash or certificate fingerprint |
| SHA256 | A SHA256 file hash |

### Graph Relationship Types

| Relationship | Meaning |
|---|---|
| Document-Indicator | A document references or contains an indicator |
| Shared Indicator | Multiple documents reference the same indicator |
| Shared Reporter | Records contain overlapping reporter metadata |
| Shared Tag | Records contain common threat metadata |
| Shared URL Path | Records contain a matching URL path |
| Temporal Proximity | Records occur within a relevant time window |

### Global Threat Intelligence Graph

The global graph provides a broader view of the intelligence repository.

It helps analysts:

- Explore relationships across collected records.
- Identify indicators referenced by multiple documents.
- Inspect potential connections between different intelligence sources.
- Understand how documents and indicators form a larger evidence network.
- Navigate the relationship structure of the threat intelligence repository.

### Uploaded Document Graph

The uploaded-document graph provides a focused view of an individual document and its associated indicators.

It helps analysts:

- Inspect indicators extracted from an uploaded report.
- Understand document-to-indicator associations.
- Explore relevant connections to other intelligence records.
- Examine indicator categories and relationship evidence.
- Focus investigation on the evidence associated with a specific document.

### Relationship Interpretation

Relationship strength values are heuristic evidence-strength scores. They are not calibrated probabilities of malicious activity, attribution, or common ownership.

For example:

- A shared IP address establishes that two records reference the same IP address.
- A shared reporter establishes that records contain matching reporting metadata.
- A shared tag establishes that records contain common metadata.
- Temporal proximity establishes that records occurred within a defined time window.

These observations can help generate investigative leads, but further evidence is required before drawing stronger conclusions.

---

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, TypeScript, Vite |
| UI Routing | React Router |
| Frontend HTTP Client | Axios |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| AI Architecture | Retrieval-Augmented Generation (RAG) |
| Embeddings | BAAI/bge-m3 |
| Embedding Runtime | Ollama |
| Embedding Persistence | PostgreSQL JSONB |
| LLM Integration | Modular provider architecture |
| Active LLM Provider | Groq |
| Threat Intelligence Sources | URLhaus, MalwareBazaar, Feodo Tracker, SSLBL |
| Experiment Tracking | MLflow |
| Pipeline and Metrics Management | DVC |
| Containerization | Docker and Docker Compose |
| Graph Visualization | React Flow |

---

## Repository Structure

```text
cyphernex-threat-intelligence/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── db/
│   │   ├── integrations/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │       ├── ai/
│   │       ├── documents/
│   │       ├── ingestion/
│   │       ├── rag/
│   │       └── ...
│   │
│   ├── alembic/
│   └── scripts/
│
├── frontend/
│   └── src/
│       ├── components/
│       ├── features/
│       │   ├── documents/
│       │   ├── ingestion/
│       │   └── ...
│       ├── services/
│       └── types/
│
├── data/
│   └── evaluation/
│
├── reports/
│
├── dvc.yaml
├── dvc.lock
├── docker-compose.yml
├── README.md
└── .gitignore
```

*The structure above highlights the main application areas. Additional modules, files, and directories may evolve as the project develops.*

---

## Getting Started

### Prerequisites

Install the following software before running CypherNex:

- Git
- Docker Desktop with Docker Compose
- Python 3.12
- Node.js and npm (for local frontend development)
- Ollama (for the local embedding service)
- A Groq API key or credentials for another configured LLM provider
- API credentials required by the selected threat intelligence integrations

### 1. Clone the Repository

```bash
git clone https://github.com/farhannaeem00/cyphernex-threat-intelligence.git

cd cyphernex-threat-intelligence
```

### 2. Configure Environment Variables

Review the environment configuration referenced by `docker-compose.yml` and the backend application.

Create your local `.env` file using the project's environment template if one is provided:

```powershell
Copy-Item .env.example .env
```

Configure the required database credentials, LLM provider settings, and integration credentials according to the environment variables used by the application.

For the local embedding service, ensure Ollama is installed and the configured embedding model is available.

The current embedding configuration uses:

```env
EMBEDDING_MODEL=bge-m3
```

The Dockerized backend connects to the host Ollama service through:

```text
http://host.docker.internal:11434
```

The current active LLM configuration uses Groq with:

```env
GROQ_MODEL=openai/gpt-oss-20b
```

Use the actual variable names defined by the project's environment configuration when setting credentials and provider options.

**Important:** Never commit `.env` files, API keys, database passwords, or other credentials to GitHub.

### 3. Start the Application with Docker

Build and start the services:

```bash
docker compose up -d --build
```

Check service status:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f
```

View backend logs:

```bash
docker compose logs -f backend
```

### 4. Access the Application

Once the services are running:

| Service | URL |
|---|---|
| Frontend Dashboard | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| MLflow Tracking UI | http://localhost:5000 |

### 5. Stop the Application

Stop running services:

```bash
docker compose stop
```

To remove containers and the Compose network without deleting named volumes:

```bash
docker compose down
```

**Do not use `docker compose down -v` if you want to preserve persistent database and application data.**

---

## Threat Intelligence Data Sources

CypherNex integrates four public threat intelligence sources to collect different types of cybersecurity indicators and intelligence records.

### 1. URLhaus

URLhaus is a threat intelligence initiative operated by abuse.ch that focuses on collecting and sharing information about malicious URLs used for malware distribution.

Official resources:

- Website: https://urlhaus.abuse.ch/
- API documentation: https://urlhaus.abuse.ch/api/

URLhaus records support malicious URL collection, hostname extraction, document storage, indicator association, and subsequent investigation.

### 2. MalwareBazaar

MalwareBazaar is a malware sample sharing platform operated by abuse.ch.

Official resources:

- Website: https://bazaar.abuse.ch/
- API documentation: https://bazaar.abuse.ch/api/

MalwareBazaar contributes malware-related intelligence, including file hashes and sample metadata. These records can be used to associate malware samples with other collected intelligence.

### 3. Feodo Tracker

Feodo Tracker is a threat intelligence service operated by abuse.ch that tracks botnet command-and-control infrastructure.

Official resources:

- Website: https://feodotracker.abuse.ch/
- API information: https://feodotracker.abuse.ch/

Feodo Tracker contributes IP address and infrastructure-related intelligence that can support investigation of potentially malicious command-and-control activity.

### 4. SSLBL

SSLBL is an SSL-based blocklist operated by abuse.ch that tracks SSL certificates associated with malicious activity.

Official resources:

- Website: https://sslbl.abuse.ch/

SSLBL contributes certificate-related intelligence, including certificate fingerprints and associated metadata.

### Data Provenance

The ingestion architecture preserves source information to support traceability and subsequent investigation.

The collected records are used for:

- Document storage.
- Indicator extraction and normalization.
- Document-to-indicator association.
- Search and retrieval.
- Relationship analysis.
- Risk assessment.
- AI-assisted investigations.

Threat intelligence records can change over time. Their presence in an intelligence feed should be interpreted in the context of the source, collection time, and available evidence.

---

## Retrieval-Augmented Generation (RAG)

CypherNex uses a Retrieval-Augmented Generation architecture to ground AI-assisted investigations in stored threat intelligence evidence.

Instead of relying exclusively on the language model's internal knowledge, the system retrieves relevant information from the collected intelligence repository and supplies it as context for analysis.

### Retrieval Pipeline

1. The analyst submits an investigation query.
2. The query is processed by the retrieval service.
3. The embedding service generates a semantic representation of the query.
4. Relevant document chunks are retrieved from the indexed intelligence repository.
5. Semantic similarity and lexical relevance contribute to retrieval ranking.
6. Relevant evidence is passed to the investigation service.
7. The configured language model generates an analytical response using the retrieved context.
8. Source references are included in the resulting investigation output.

### Embedding Model

CypherNex uses **BAAI/bge-m3** for multilingual and semantic text embeddings.

The embedding model is served locally through Ollama.

Current configuration:

| Setting | Value |
|---|---|
| Embedding Model | `bge-m3` |
| Embedding Runtime | Ollama |
| Embedding Dimensions | 1024 |
| Storage | PostgreSQL JSONB |
| Retrieval Architecture | Semantic and lexical retrieval |

The current implementation persists embedding vectors in PostgreSQL JSONB. This is distinct from a dedicated pgvector-based implementation.

### Retrieval Scoring

The current retrieval service combines semantic similarity and lexical overlap:

```text
Combined Score =
    0.82 × Semantic Similarity
  + 0.18 × Lexical Overlap
```

This scoring approach balances semantic relevance with direct term matching.

### LLM Integration

CypherNex uses a modular LLM provider architecture to separate language-model execution from the retrieval and investigation components.

The current active configuration uses Groq with the `openai/gpt-oss-20b` model.

This separation allows the provider and model configuration to be changed without redesigning the complete investigation pipeline.

### Evidence Integrity

CypherNex is designed around the following principles:

- Retrieved evidence should remain traceable to its source.
- Analytical relationships should be described as possible connections where appropriate.
- Shared infrastructure does not establish common ownership.
- Risk classifications should not be interpreted as proof of compromise.
- AI-generated conclusions should not be presented as independently verified facts.

---

## Risk Assessment

CypherNex provides rule-based risk triage using available threat intelligence information.

Risk assessments help analysts prioritize records for further investigation.

The assessment process is intended to support security analysis by organizing relevant findings and their supporting context.

Risk levels should be treated as analytical classifications rather than statistically calibrated probabilities.

A high-risk classification does not, by itself, prove that a system has been compromised.

---

## API Overview

The backend exposes REST API endpoints through FastAPI.

Interactive API documentation is available at:

```text
http://localhost:8000/docs
```

### Main API Areas

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health check |
| POST | `/api/ingestion/urlhaus` | Ingest URLhaus records |
| POST | `/api/ingestion/malwarebazaar` | Ingest MalwareBazaar records |
| POST | `/api/ingestion/feodo-tracker` | Ingest Feodo Tracker records |
| POST | `/api/ingestion/sslbl` | Ingest SSLBL records |
| GET | `/api/graph/` | Retrieve graph data |
| POST | `/api/graph/discover` | Discover potential graph relationships |
| GET | `/api/graph/documents/{document_id}` | Retrieve graph data for a document |

Additional document, search, risk, and investigation routes are available through the FastAPI application.

The exact request methods, parameters, and response schemas should be checked in the interactive API documentation for the current application version.

### Example: Health Check

```bash
curl http://localhost:8000/health
```

### Example: URLhaus Ingestion

```bash
curl -X POST http://localhost:8000/api/ingestion/urlhaus
```

### Example: MalwareBazaar Ingestion

```bash
curl -X POST http://localhost:8000/api/ingestion/malwarebazaar
```

### Example: Feodo Tracker Ingestion

```bash
curl -X POST http://localhost:8000/api/ingestion/feodo-tracker
```

### Example: SSLBL Ingestion

```bash
curl -X POST http://localhost:8000/api/ingestion/sslbl
```

### Example: Relationship Graph

```bash
curl http://localhost:8000/api/graph/
```

### Example: Document-Specific Graph

Replace `DOCUMENT_ID` with an existing document ID:

```bash
curl http://localhost:8000/api/graph/documents/DOCUMENT_ID
```

Refer to the interactive API documentation for complete request and response schemas.

**Operational note:** Relationship discovery can be computationally expensive on a large intelligence repository. It should be executed through the intended application workflow and with appropriate resource considerations.

---

## Evaluation and Experiment Tracking

CypherNex uses DVC and MLflow to support reproducible RAG evaluation and experiment tracking.

### Evaluation Metrics

The evaluation pipeline measures:

- **Precision@K:** Proportion of retrieved results that are relevant within the top K results.
- **Recall@K:** Proportion of relevant results retrieved within the top K results.
- **Mean Reciprocal Rank (MRR):** Ranking quality based on the position of the first relevant result.
- **Mean Latency:** Average retrieval execution time.

### Recorded Evaluation Baseline

The following metrics were recorded in the project's evaluation run:

| Metric | Result |
|---|---:|
| Queries evaluated | 5 |
| K | 5 |
| Precision@5 | 0.20 |
| Recall@5 | 0.60 |
| MRR | 0.60 |
| Mean latency | 5,786.74 ms |

These results represent the current evaluation baseline using a small five-query evaluation dataset. They should not be interpreted as evidence of production-scale retrieval performance.

### DVC

DVC manages the RAG evaluation pipeline and its tracked metrics.

Check pipeline status:

```bash
dvc status
```

Display recorded metrics:

```bash
dvc metrics show
```

Run the evaluation pipeline:

```bash
dvc repro
```

### MLflow

MLflow tracks evaluation experiments, parameters, metrics, and artifacts.

The tracking service is managed through Docker Compose.

Open the tracking UI:

```text
http://localhost:5000
```

The recorded evaluation run:

| Field | Value |
|---|---|
| Experiment | `cyphernex-rag-evaluation` |
| Experiment ID | `1` |
| Run ID | `2e979ea2158f43e1abbcfecc92c6db18` |
| Run status | `FINISHED` |

---

## Database and Data Management

CypherNex uses PostgreSQL for structured threat intelligence and investigation storage.

The database stores information associated with:

- Documents.
- Indicators.
- Document-indicator associations.
- Document chunks and embeddings.
- Findings.
- Citations.
- Relationships.
- Investigation records.

Database schema changes are managed through Alembic migrations.

The database supports the ingestion, retrieval, investigation, and relationship analysis workflows.

Database data should be preserved when restarting or rebuilding application containers.

Do not use destructive database reset commands on an existing installation unless you have verified backups and explicitly intend to reset the data.

---

## Testing and Quality Assurance

The project has undergone application and integration checks covering:

- Backend health endpoint.
- Frontend build and application startup.
- Frontend-to-backend API connectivity.
- Threat intelligence source connectivity.
- Feed ingestion and duplicate handling.
- Document and indicator persistence.
- Indicator extraction from uploaded documents.
- Document-to-indicator associations.
- Document indexing and embedding generation.
- Search and retrieval workflows.
- Relationship graph retrieval.
- Uploaded-document-specific graph visualization.
- Risk assessment retrieval.
- Investigation creation and persistence.
- Saved investigation retrieval.
- Docker service health.
- DVC evaluation and MLflow experiment tracking.

These checks reflect the workflows tested during development. Additional automated tests, larger-scale evaluation, and security validation remain important for future releases.

---

## Known Limitations and Future Improvements

CypherNex is an evolving threat intelligence investigation platform. The following areas provide opportunities for further development.

### Current Limitations

- Threat intelligence coverage depends on the availability and quality of external sources.
- The evaluation dataset contains only five queries and is not sufficient for broad performance generalization.
- Risk assessments use rule-based triage and should not be interpreted as calibrated probabilities.
- Relationship confidence scores are heuristic.
- Citation references do not independently establish semantic entailment between every claim and its source.
- Shared indicators and infrastructure do not prove common threat-actor attribution.
- Embeddings are currently persisted in PostgreSQL JSONB rather than a dedicated pgvector implementation.
- Retrieval performance and scalability require additional testing with larger datasets.
- AI-generated findings require analyst review and validation against original evidence.

### Potential Future Enhancements

- Integrate additional threat intelligence sources.
- Expand labelled retrieval evaluation datasets.
- Improve retrieval ranking and document-level evaluation.
- Introduce dedicated vector indexing with pgvector.
- Add stronger evidence-to-claim validation.
- Introduce analyst feedback and investigation review workflows.
- Improve graph-based correlation and relationship explanations.
- Add role-based access control and audit logging.
- Expand automated testing and security validation.
- Optimize retrieval and embedding performance for larger datasets.
- Improve monitoring and observability across ingestion and investigation services.

---

## Security and Responsible Use

CypherNex is intended to support cybersecurity research, threat intelligence analysis, and defensive security investigations.

Users should:

- Protect API keys and database credentials.
- Avoid committing secrets or sensitive data.
- Verify AI-generated findings against original sources.
- Treat inferred relationships as investigative leads.
- Validate risk assessments independently.
- Avoid treating AI-generated attribution as confirmed fact.
- Handle threat intelligence indicators in a controlled environment.

Threat intelligence data may contain malicious URLs, malware-related references, and other potentially dangerous indicators.

Do not open or execute suspicious resources directly on production systems.

---

## Contributing

Contributions and suggestions are welcome.

A typical contribution workflow:

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test the affected functionality.
5. Submit a pull request with a clear description.

Please avoid committing credentials, local database files, generated artifacts, or personal environment configuration.

---

## Author

**Farhan Naeem**

Computer Science | AI Engineering | Cybersecurity | Threat Intelligence

GitHub: [@farhannaeem00](https://github.com/farhannaeem00)

Project Repository: [CypherNex — AI-Powered Digital Threat Intelligence and Investigation Assistant](https://github.com/farhannaeem00/cyphernex-threat-intelligence)

---

## License

No license has been specified for this repository yet.

Unless a license is added, the project should be treated as having all rights reserved. Add an appropriate open-source license if you intend to permit reuse, modification, and redistribution.

---

<p align="center">
  <strong>CypherNex — Connecting Threat Intelligence. Supporting Evidence-Based Investigation.</strong>
</p>
