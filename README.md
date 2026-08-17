# 🏦 BankOps AI

**Banking Operations & Service Resolution Copilot**

BankOps AI is an **Applied AI system for banking operations** that combines **RAG, Hybrid Retrieval, Reranking, Agentic AI, Tools, Memory, PostgreSQL, Qdrant, FastAPI, and Streamlit**.

It helps support/operations teams handle workflows such as:

* KYC issues
* Account operations
* Card issues
* Failed / pending transactions
* Payments
* Fraud alerts
* Customer complaints
* Case escalation

> ⚠️ **Synthetic data only.** This project is for learning, demonstration, and capstone purposes. It does not connect to real banking systems or real customer data.

---

## ⚡ Quick Start

### 1. Clone & enter the project

```bash
git clone <your-repository-url>
cd bankops-ai
```

### 2. Create virtual environment

**Windows**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create environment file

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS**

```bash
cp .env.example .env
```

Add the required API/database configuration to `.env`.

---

## 🐳 Start Infrastructure

BankOps AI uses:

* **PostgreSQL** → operational/structured data
* **Qdrant** → vector database for RAG

Start them with:

```bash
docker compose up -d
```

Check running services:

```bash
docker compose ps
```

Stop services:

```bash
docker compose down
```

---

## 🗄️ Seed Database

Populate the synthetic banking database:

```bash
python scripts/seed_database.py
```

This creates sample data for:

```text
Customers
Accounts
Cards
Transactions
KYC Records
Cases
Fraud Alerts
```

---

## 📚 Build the Knowledge Base

Place banking knowledge files inside:

```text
data/documents/
```

Then run:

```bash
python scripts/ingest.py
```

The ingestion pipeline:

```text
Documents
   ↓
Parse
   ↓
Clean
   ↓
Chunk
   ↓
Embed
   ↓
Qdrant
```

---

# 🚀 Run the Application

## Terminal 1 — FastAPI

```bash
uvicorn src.api.main:app --reload --port 8000
```

API:

```text
http://localhost:8000
```

Swagger:

```text
http://localhost:8000/docs
```

Health check:

```text
http://localhost:8000/health
```

---

## Terminal 2 — Streamlit

```bash
streamlit run ui/streamlit_app.py
```

Open the URL shown by Streamlit, normally:

```text
http://localhost:8501
```

---

# 🧠 How It Works

At a high level:

```text
                    User
                     │
                     ▼
                Streamlit
                     │
                     ▼
                 FastAPI
                     │
                     ▼
              Agent Orchestrator
                 │    │    │
                 │    │    └── Memory
                 │    │
                 │    └────── Tools → PostgreSQL
                 │
                 ▼
                  RAG
                   │
          ┌────────┴────────┐
          ▼                 ▼
       Dense              Sparse
     Retrieval           Retrieval
          │                 │
          └────────┬────────┘
                   ▼
              Hybrid Search
                   │
                   ▼
               Reranking
                   │
                   ▼
                Context
                   │
                   ▼
                  LLM
                   │
                   ▼
             Final Response
```

---

# 🧩 Main Components

| Component         | Purpose                                   |
| ----------------- | ----------------------------------------- |
| **FastAPI**       | Backend API                               |
| **Streamlit**     | Web UI                                    |
| **Agent**         | Reasoning + tool orchestration            |
| **RAG**           | Knowledge-grounded responses              |
| **Retrieval**     | Dense + sparse + hybrid search            |
| **Reranking**     | Improve retrieved context                 |
| **Qdrant**        | Vector database                           |
| **PostgreSQL**    | Banking operational data                  |
| **Tools**         | Customer/account/card/transaction actions |
| **Memory**        | Conversation context                      |
| **Evaluation**    | Measure AI quality                        |
| **Observability** | Logs + runtime metrics                    |

---

# 📂 Project Structure

```text
bankops-ai/
│
├── config/                 # Environment configuration
│
├── data/
│   ├── documents/          # Banking policies / SOPs / knowledge
│   ├── seed/               # Synthetic operational data
│   └── evaluation/         # Evaluation datasets
│
├── scripts/
│   ├── ingest.py           # Build Qdrant knowledge base
│   ├── seed_database.py    # Seed PostgreSQL
│   ├── evaluate.py         # Run evaluation
│   └── benchmark.py        # Run benchmarks
│
├── src/
│   ├── api/                # FastAPI routes
│   ├── ingestion/          # Document ingestion
│   ├── chunking/           # Chunking strategies
│   ├── embeddings/         # Embedding providers
│   ├── vectorstore/        # Qdrant integration
│   ├── retrieval/          # Dense / sparse / hybrid retrieval
│   ├── reranking/          # Cross-encoder reranking
│   ├── rag/                # RAG pipeline
│   ├── llm/                # LLM providers
│   ├── agent/              # Agent orchestration
│   ├── tools/              # Banking tools
│   ├── memory/             # Conversation memory
│   ├── domain/             # Business rules
│   ├── database/           # PostgreSQL models/repositories
│   ├── evaluation/         # AI evaluation
│   ├── observability/      # Logs / telemetry
│   ├── security/           # Validation / authorization
│   └── utils/              # Shared utilities
│
├── ui/                     # Streamlit application
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── evaluation/
│
├── evaluation/             # Evaluation outputs/reports
├── notebooks/              # Experiments
├── logs/                   # Runtime logs
│
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
├── Makefile
└── README.md
```

---

# 🔍 RAG Pipeline

```text
User Query
    ↓
Query Processing
    ↓
Dense Search + Sparse Search
    ↓
Hybrid Fusion
    ↓
Top Candidates
    ↓
Reranking
    ↓
Relevant Context
    ↓
LLM
    ↓
Grounded Answer + Sources
```

---

# 🤖 Agent Pipeline

The agent can combine:

```text
RAG
+
Database Tools
+
Business Rules
+
Memory
+
Case / Escalation Actions
```

Example:

```text
"UPI failed but ₹8,500 was debited"
                │
                ▼
              Agent
                │
        ┌───────┴───────┐
        ▼               ▼
 get_transaction()    RAG
        │               │
        ▼               ▼
 Transaction DB     Payment Policy
        │               │
        └───────┬───────┘
                ▼
         Business Rules
                │
         ┌──────┴──────┐
         ▼             ▼
      Resolve       Create Case
```

---

# 🏦 Supported Core Workflows

### KYC

```text
KYC status
Re-KYC
Expired KYC
Required documents
KYC rejection
```

### Transactions

```text
Failed
Pending
Reversed
Duplicate
Dispute
Status lookup
```

### Cards

```text
Lost card
Card blocking
Replacement
PIN issues
ATM/POS issues
```

### Fraud

```text
Suspicious transaction
Fraud alert
Unauthorized activity
Fraud escalation
```

### Complaints

```text
Create case
Check status
SLA
Escalation
Closure
```

Additional banking domains are designed to be extendable through the same architecture.

---

# 🔐 Configuration

All environment-specific values are loaded from `.env`.

Typical configuration:

```env
APP_NAME=bankops-ai
APP_ENV=development

LLM_PROVIDER=groq
GROQ_API_KEY=
GROQ_MODEL=

EMBEDDING_MODEL=

QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=
QDRANT_COLLECTION=bankops_knowledge

DATABASE_URL=

CHUNK_SIZE=
CHUNK_OVERLAP=

DENSE_TOP_K=
SPARSE_TOP_K=
HYBRID_TOP_K=
RERANK_TOP_K=
FINAL_TOP_K=

MAX_AGENT_STEPS=
```

Never commit:

```text
.env
API keys
Passwords
Real customer information
```

---

# 🧪 Testing

Run all tests:

```bash
pytest
```

Run unit tests:

```bash
pytest tests/unit
```

Run integration tests:

```bash
pytest tests/integration
```

Run evaluation tests:

```bash
pytest tests/evaluation
```

---

# 📊 Evaluation

Run:

```bash
python scripts/evaluate.py
```

The system evaluates:

### Retrieval

```text
Recall@K
Precision@K
MRR
```

### RAG

```text
Faithfulness
Context Relevance
Answer Relevance
Citation Correctness
```

### Agent

```text
Tool Selection
Task Completion
Agent Steps
```

### Business

```text
Correct Resolution
Correct Escalation
Correct Policy Routing
```

---

# 🛠️ Useful Commands

```bash
# Start infrastructure
docker compose up -d

# Stop infrastructure
docker compose down

# Seed database
python scripts/seed_database.py

# Build RAG knowledge base
python scripts/ingest.py

# Run API
uvicorn src.api.main:app --reload --port 8000

# Run UI
streamlit run ui/streamlit_app.py

# Run tests
pytest

# Run evaluation
python scripts/evaluate.py
```

---

# 🔄 Typical Development Flow

```text
1. Start Docker
      ↓
2. Seed PostgreSQL
      ↓
3. Ingest documents
      ↓
4. Start FastAPI
      ↓
5. Start Streamlit
      ↓
6. Test chat/workflows
      ↓
7. Run pytest
      ↓
8. Run evaluation
```

---

# 🧪 Example Queries

Try:

```text
Customer's KYC has expired. What should be done?

UPI payment failed but the account was debited.

Customer lost their debit card. Block it.

Show the status of transaction TXN-10025.

A customer complaint has exceeded its SLA.

A suspicious transaction has been detected. What is the next operational step?
```

---

# 🔒 Safety

BankOps AI uses **synthetic banking data**.

The system is designed so that:

```text
LLM
 ↓
Tool
 ↓
Authorization
 ↓
Business Rules
 ↓
Database
```

The LLM does not directly modify database records.

Sensitive actions should pass authorization and validation before execution.

---

# 🧱 Architecture Principles

```text
Configuration → Environment based
Knowledge → RAG
Structured data → PostgreSQL
Vector search → Qdrant
Reasoning → Agent
Actions → Tools
Rules → Domain layer
Quality → Evaluation
Runtime → Observability
Access → Security
API → FastAPI
UI → Streamlit
```

---

# 📌 Current Status

**Version:** `0.1.0`

**Stage:** Active Development

**Architecture:** Modular Monolith

**Data:** Synthetic

**Backend:** FastAPI

**UI:** Streamlit

**Vector DB:** Qdrant

**Database:** PostgreSQL

**AI:** RAG + Agentic AI

**Deployment:** Docker

---

# 🚧 Future Extensions

Possible future additions:

```text
Authentication
RBAC
Redis caching
Advanced tracing
Prometheus/Grafana
Human approval workflows
MCP integration
Cloud deployment
Advanced agent planning
Multi-agent workflows
```

These are not required for the initial MVP.

---

# 👨‍💻 Quick Reference

```text
PROJECT       → BankOps AI
DOMAIN        → Banking Operations
BACKEND       → FastAPI
UI            → Streamlit
LLM           → Configurable
RAG           → Hybrid Retrieval + Reranking
VECTOR DB     → Qdrant
DATABASE      → PostgreSQL
AGENT         → Single Agent
TOOLS         → Banking Operations
MEMORY        → Session + Operational
EVALUATION    → Retrieval + RAG + Agent + Business
DEPLOYMENT    → Docker
DATA          → Synthetic
```

---

## 🚀 Start Here

```bash
docker compose up -d
python scripts/seed_database.py
python scripts/ingest.py
uvicorn src.api.main:app --reload --port 8000
streamlit run ui/streamlit_app.py
```

Then open:

```text
API      → http://localhost:8000/docs
UI       → http://localhost:8501
Qdrant   → http://localhost:6333
```
