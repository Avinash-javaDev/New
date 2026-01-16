# CRM RAG (FastAPI + Pinecone + OpenAI)

A small FastAPI service that answers CRM/policy questions using Retrieval-Augmented Generation (RAG).

- **Vector search**: Pinecone
- **Embeddings + chat**: OpenAI
- **Session memory**: Redis (per `session_id`)
- **Client lookup**: MongoDB (when intent is `CLIENT_LOOKUP`)
- **PII masking**: simple regex-based redaction before retrieval and before returning the final answer

## Workflow diagram

```mermaid
flowchart LR
  subgraph Ingest
    A1["data/policy.txt or other docs"]
    A2["chunk_text"]
    A3["OpenAI embeddings<br/>text-embedding-3-small"]
    A4["Pinecone upsert<br/>(metadata: org_id, doc_id, source, text)"]
    A1 --> A2 --> A3 --> A4
  end

  subgraph Query
    Q1["Client app"]
    Q2["POST /rag/chat<br/>query, org_id, session_id"]
    Q3["mask_pii(query)"]
    Q4["load last 3 turns<br/>from Redis"]
    Q5["intent_router"]

    Q1 --> Q2 --> Q3 --> Q4 --> Q5

    Q5 -->|"CLIENT_LOOKUP"| L1["entity_extractor<br/>(name, field)"]
    L1 --> L2["MongoDB<br/>find client by org_id + name"]
    L2 --> L3["policy check<br/>(sensitive fields)"]
    L3 -->|"allowed"| L4["format + mask_pii<br/>return + save to Redis"]

    Q5 -->|"KNOWLEDGE_QUERY"| R1["OpenAI embeddings<br/>(embed query)"]
    R1 --> R2["Pinecone query<br/>filter: org_id"]
    R2 --> R3["build context<br/>(mask_pii per chunk)"]
    R3 --> R4["LLM answer<br/>(gpt-4o-mini)"]
    R4 --> R5["mask_pii(answer)"]
    R5 --> R6["save to Redis<br/>return answer"]
  end

```

## Prerequisites

- Python 3.10+ (3.11/3.12 recommended)
- A Pinecone index configured for the embedding model you use
- An OpenAI API key
- Redis (for chat history)
- MongoDB (for client lookup)

## Setup

### 1) Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
pip install -r requirements.txt
```

### 3) Configure environment variables

Create a `.env` file in the repo root (this project’s `.gitignore` ignores it):

```env
# OpenAI
OPENAI_API_KEY=your_openai_key

# Pinecone
PINECONE_API_KEY=your_pinecone_key
PINECONE_INDEX=your_pinecone_index_name

# Redis (sessions)
REDIS_URL=redis://localhost:6379/0

# MongoDB (client lookup)
MONGO_URI=mongodb://localhost:27017
```

Notes:
- `PINECONE_INDEX` must exist and match the embedding dimension for `text-embedding-3-small`.
- If you don’t need client lookup, you can skip MongoDB — but the `/rag/chat` path may still import Mongo modules.

## Run

### 1) Start dependencies

- Start **Redis** on `localhost:6379`
- Start **MongoDB** on `localhost:27017`

(Use Docker, services, or local installs — any is fine.)

### 2) (Optional) Add a test CRM client to MongoDB

```powershell
python test_db.py
```

### 3) Ingest a document into Pinecone

This repo includes a simple ingest script that chunks `data/policy.txt` and upserts it to Pinecone with `org_id=org_123`:

```powershell
python ingest_test.py
```

### 4) Start the API

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The service will be available at:
- `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`

## Use the API

The main endpoint is:

- `POST /rag/chat`

It currently expects parameters as query string values:

```powershell
curl -X POST "http://127.0.0.1:8000/rag/chat?query=What%20does%20the%20policy%20say%20about%20refunds%3F&org_id=org_123&session_id=session_1"
```

Example client lookup:

```powershell
curl -X POST "http://127.0.0.1:8000/rag/chat?query=What%20is%20the%20email%20of%20Rajeeva%3F&org_id=org_123&session_id=session_1"
```

## Repo map 

- `app/main.py` – FastAPI app entrypoint
- `app/api.py` – `/rag/chat` route
- `app/ingest.py` + `ingest_test.py` – document ingestion to Pinecone
- `app/retriever.py` + `app/embeddings.py` – embedding + Pinecone query
- `app/session.py` – Redis-backed session history
- `app/db.py` + `app/client_retriever.py` – Mongo-backed CRM lookup
- `app/pii.py` + `app/policy.py` – PII masking + sensitive field policy
