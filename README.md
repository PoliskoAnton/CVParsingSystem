# CV Parsing System

A microservices-based system for uploading, processing, and semantically searching CVs/resumes.

## System Architecture

```
                                CV PARSING SYSTEM
┌────────────────────────────────────────────────────────────────────────┐
│                                                                        │
│   ┌─────────────┐         ┌─────────────┐         ┌─────────────┐      │
│   │   Client    │         │    Redis    │         │ PostgreSQL  │      │
│   │  (Browser)  │         │   Pub/Sub   │         │  (Metadata) │      │
│   └──────┬──────┘         └──────┬──────┘         └──────┬──────┘      │
│          │                       │                       │             │
│          ▼                       │                       │             │
│   ┌─────────────┐                │                       │             │
│   │ API Gateway │◄───────────────┼───────────────────────┘             │
│   │  (FastAPI)  │                │                                     │
│   │  Port 8000  │                │                                     │
│   └──────┬──────┘                │                                     │
│          │                       │                                     │
│          │ cv:uploaded           │                                     │
│          ▼                       ▼                                     │
│   ┌─────────────┐         ┌─────────────┐                              │
│   │    Text     │────────►│  Embedding  │                              │
│   │ Extraction  │         │   Service   │                              │
│   │  (PyMuPDF)  │         │ (SentenceT) │                              │
│   └─────────────┘         └──────┬──────┘                              │
│          │                       │                                     │
│          │ cv:extracted          │                                     │
│          └───────────────────────┘                                     │
│                                  │                                     │
│                                  ▼                                     │
│                           ┌─────────────┐                              │
│                           │  ChromaDB   │                              │
│                           │ (Vectors)   │                              │
│                           └─────────────┘                              │
│                                                                        │
└────────────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│  Upload  │     │  Store   │     │  Extract │     │  Chunk   │     │  Store   │
│    CV    │────►│  File +  │────►│   Text   │────►│    &     │────►│ Vectors  │
│  (PDF)   │     │ Metadata │     │ (PyMuPDF)│     │  Embed   │     │(ChromaDB)│
└──────────┘     └──────────┘     └──────────┘     └──────────┘     └──────────┘
                      │                                                   │
                      ▼                                                   ▼
                 PostgreSQL                                          ChromaDB
```

## Project Structure

```
CVParsingSystem/
│
├── api-gateway/                    # Main API service
│   ├── app/
│   │   ├── main.py                 # FastAPI app
│   │   ├── config.py               # Settings
│   │   ├── routers/
│   │   │   ├── cv.py               # /cv endpoints
│   │   │   └── search.py           # /search endpoint
│   │   ├── services/
│   │   │   └── cv_service.py       # Upload logic
│   │   ├── models/
│   │   │   └── cv_model.py         # DB schema
│   │   └── database/
│   │       └── database.py         # DB connection
│   └── requirements.txt
│
├── text-extraction-service/        # Text extraction worker
│   ├── app/
│   │   ├── main.py                 # Redis subscriber
│   │   ├── config.py
│   │   └── extractors/
│   │       ├── pdf_extractor.py
│   │       └── docx_extractor.py
│   └── requirements.txt
│
├── embedding-service/              # Embedding worker
│   ├── app/
│   │   ├── main.py                 # Redis subscriber
│   │   ├── config.py
│   │   ├── chunker.py              # Section-based chunking
│   │   ├── embedder.py             # Sentence-Transformers
│   │   └── chroma_client.py        # ChromaDB operations
│   ├── requirements.txt
│   └── .env.example
│
├── docker-compose.yml              # Infrastructure setup
├── .gitignore
└── README.md
```

## API Endpoints

```
┌────────────────────────────────────────────────────────────────┐
│                        API GATEWAY                             │
├────────────────────────────────────────────────────────────────┤
│  POST   /cv/upload        Upload CV file (PDF/DOCX)           │
│  GET    /cv/all           List all CVs                        │
│  GET    /cv/{id}          Get CV details                      │
│  GET    /cv/{id}/status   Get processing status               │
│  POST   /search           Semantic search                     │
└────────────────────────────────────────────────────────────────┘
```

## Tech Stack

```
┌─────────────────┬─────────────────────────────────┐
│ Component       │ Technology                      │
├─────────────────┼─────────────────────────────────┤
│ API Framework   │ FastAPI (async)                 │
│ Database        │ PostgreSQL + asyncpg            │
│ Vector Store    │ ChromaDB                        │
│ Message Broker  │ Redis Pub/Sub                   │
│ Text Extraction │ PyMuPDF, python-docx            │
│ Embeddings      │ Sentence-Transformers           │
│ Model           │ all-MiniLM-L6-v2 (384 dims)     │
└─────────────────┴─────────────────────────────────┘
```

## Prerequisites

- Python 3.11+
- PostgreSQL (running on localhost:5432)
- Redis (running on localhost:6379)

## Installation

```bash
# Install dependencies for each service
cd api-gateway && pip install -r requirements.txt
cd ../text-extraction-service && pip install -r requirements.txt
cd ../embedding-service && pip install -r requirements.txt
```

## Environment Setup

Copy example environment files and configure:

```bash
# API Gateway
cp api-gateway/.env.example api-gateway/app/.env

# Text Extraction Service
cp text-extraction-service/.env.example text-extraction-service/.env

# Embedding Service
cp embedding-service/.env.example embedding-service/.env
```

### Required Environment Variables

| Service | Variable | Description |
|---------|----------|-------------|
| API Gateway | `DATABASE_URL` | PostgreSQL connection string |
| API Gateway | `REDIS_URL` | Redis connection URL |
| Text Extraction | `REDIS_URL` | Redis connection URL |
| Embedding | `REDIS_URL` | Redis connection URL |

## Database Setup

Create the CV table in PostgreSQL:

```sql
CREATE TABLE cv (
    id SERIAL PRIMARY KEY,
    filename VARCHAR NOT NULL,
    filepath VARCHAR NOT NULL,
    file_size INTEGER NOT NULL,
    status VARCHAR NOT NULL DEFAULT 'uploaded',
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## How to Start the System

```bash
# Terminal 1: Start Redis
redis-server
```

```bash
# Terminal 2: API Gateway
cd api-gateway
uvicorn app.main:app --reload --port 8000
```

```bash
# Terminal 3: Text Extraction Service
cd text-extraction-service/app
python main.py
```

```bash
# Terminal 4: Embedding Service
cd embedding-service/app
python main.py
```

## Usage Examples

### Upload a CV
```bash
curl -X POST -F "file=@resume.pdf" http://localhost:8000/cv/upload
```

### Check CV Status
```bash
curl http://localhost:8000/cv/1/status
```

### CV Processing Statuses

| Status | Description |
|--------|-------------|
| `UPLOADED` | File saved, waiting for processing |
| `PROCESSING` | Text extraction in progress |
| `PROCESSED` | Fully processed, embeddings stored |
| `ERROR` | Processing failed |

### Search CVs
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "python developer", "n_results": 5}'
```

---

## Chunking Strategy

### Approach: Section-Based Chunking

CVs are split into meaningful sections based on common headers:
- Education
- Work Experience
- Skills (Hard/Soft/Technical)
- Languages
- Hobbies/Interests
- Projects
- Certifications

### Why Section-Based?

1. **Semantic Coherence**: Each chunk contains related information (e.g., all skills stay together)
2. **Better Search Results**: Searching "python developer" matches the Skills section directly
3. **CV-Specific**: Unlike fixed-size chunking, this understands CV structure
4. **Metadata Preservation**: Each chunk knows its section type for filtered searches

### Trade-offs
| Pro | Con |
|-----|-----|
| Meaningful semantic units | Depends on recognizable headers |
| Better search accuracy | May miss unusual CV formats |
| Section-level filtering | Requires regex pattern matching |

---

## Embedding Model

### Model: `all-MiniLM-L6-v2`

| Property | Value |
|----------|-------|
| Dimensions | 384 |
| Model Size | ~80MB |
| Speed | ~50ms per embedding |
| Max Tokens | 256 (~200 words) |

### Why This Model?

| Factor | all-MiniLM-L6-v2 | OpenAI Embeddings |
|--------|------------------|-------------------|
| Cost | Free (local) | $0.00002/1K tokens |
| Speed | ~50ms | ~200ms (API latency) |
| Privacy | Data stays local | Sent to OpenAI |
| Quality | Good | Excellent |

### Advantages
- **Free & Local**: No API costs, no rate limits
- **Fast**: Runs locally with low latency
- **Privacy**: CV data never leaves your server
- **Small**: Lightweight model, easy to deploy

### Limitations
- **English-Optimized**: May perform worse on non-English CVs
- **Context Length**: Max 256 tokens per chunk
- **Quality**: Not as accurate as larger commercial models

---

## Docker Setup (Optional)

Start all infrastructure with Docker Compose:

```bash
docker-compose up -d
```

This starts:
- PostgreSQL on port 5432
- Redis on port 6379

Then start the services manually or use process manager.

---

## Event Flow (Redis Pub/Sub)

```
cv:uploaded   → Text Extraction Service listens
cv:extracted  → Embedding Service listens
cv:status     → API Gateway listens (updates DB)
```

---

## License

MIT
