# 💊 Drug Information RAG Agent

A conversational AI agent that answers pharmaceutical questions by combining local vector search with live web search and persistent memory across sessions. Supports both local LLMs (Ollama) and cloud LLMs (OpenAI) — swap via a single config change.

---

## What It Does

- Answers pharmaceutical queries using local drug PDFs (prescribing info, monographs, clinical data)
- Falls back to live web search (Tavily) when local documents are insufficient
- Remembers user context across sessions using persistent memory (Mem0)
- The LLM autonomously decides which tool to call per query — it is a true agent, not a hardwired pipeline
- Clean chat UI via Streamlit with PDF upload and multi-session support
- Also exposes an OpenAI-compatible REST API for external integrations

---

## Architecture

```
User (Streamlit UI)
        │
        ▼
  LangGraph ReAct Agent  ◄──  Mem0 (persistent memory via Qdrant)
        │
        ├──► Tool 1: search_drug_documents → Qdrant (local PDF chunks)
        └──► Tool 2: Tavily API            → Live web search
```

**Flow per query:**
1. Mem0 loads relevant memories from past sessions
2. ReAct agent runs — LLM decides which tool(s) to call
3. Tool 1 searches local PDFs first (always)
4. Tool 2 searches the web if local results are insufficient
5. Answer is generated and returned
6. Mem0 saves the exchange for future sessions

---

## Stack

| Component | Technology |
|---|---|
| LLM | OpenAI `gpt-4o-mini` (swappable) |
| Embeddings | `nomic-embed-text` via Ollama (local) |
| Vector DB | Qdrant (Docker) |
| Memory | Mem0 backed by Qdrant |
| Orchestration | LangGraph ReAct agent |
| PDF Retrieval | LangChain + Qdrant retriever tool |
| Web Search | Tavily API |
| UI | Streamlit |
| API Layer | FastAPI + Uvicorn (OpenAI-compatible) |

---

## Project Structure

```
drug-rag-agent/
├── app.py                  # Streamlit chat UI
├── agent.py                # LangGraph ReAct agent + tool definitions
├── api.py                  # FastAPI OpenAI-compatible endpoint
├── ingestion.py            # PDF ingestion pipeline
├── memory.py               # Mem0 initialisation
├── config.py               # All settings (models, ports, collection names)
├── main.py                 # Terminal fallback chat loop
├── prompts/
│   ├── __init__.py
│   ├── system_prompt.py    # Agent system prompt
│   └── tool_descriptions.py # Tool descriptions for LLM routing
├── data/                   # Drop your PDFs here
├── .env.example            # Environment variable template
└── requirements.txt
```

---

## Setup

### Prerequisites

- Python 3.11+
- Docker
- [Ollama](https://ollama.com)

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/drug-rag-agent.git
cd drug-rag-agent
```

### 2. Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Set up environment variables

```bash
cp .env.example .env
```

Fill in your API keys in `.env`:
```
TAVILY_API_KEY=your_tavily_key_here
OPENAI_API_KEY=your_openai_key_here
```

Get a free Tavily key at [tavily.com](https://tavily.com).

### 4. Start Qdrant

```bash
docker run -d --name qdrant \
  -p 6333:6333 \
  -v $(pwd)/qdrant_storage:/qdrant/storage \
  qdrant/qdrant
```

### 5. Pull Ollama embedding model

```bash
ollama pull nomic-embed-text
```

### 6. Add your PDFs and run ingestion

Drop your pharmaceutical PDFs into the `data/` folder, then:

```bash
python3 ingestion.py
```

Verify ingestion at `http://localhost:6333/dashboard` — you should see the `drug_knowledge` collection with points.

### 7. Run the app

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Daily Startup

```bash
docker start qdrant
source .venv/bin/activate
streamlit run app.py
```

---

## Optional: REST API (OpenAI-compatible)

To expose the agent as an API endpoint:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

Endpoint: `POST http://localhost:8000/v1/chat/completions`

Compatible with any OpenAI-format client including Open WebUI.

---

## Key Design Decisions

**Why LangGraph over a hardwired pipeline?**
The LLM decides which tools to call per query based on tool descriptions. It searches local PDFs first, falls back to web search when needed, and can call both tools in a single turn for multi-drug queries.

**Why local embeddings?**
`nomic-embed-text` runs via Ollama — no API cost, no data leaving your machine. Only the LLM reasoning step uses an external API (OpenAI).

**Why Mem0?**
Pharmaceutical consultants ask follow-up questions across sessions. Mem0 stores context (e.g. "user focuses on paediatric dosing") and injects it into future queries automatically.

**Why two Qdrant collections?**
`drug_knowledge` stores PDF chunks (written by ingestion.py). `mem0_memories` stores conversation memories (managed entirely by Mem0). Keeping them separate avoids cross-contamination.

---

## Swapping the LLM

The LLM is configurable in `config.py`. To use a local model instead of OpenAI:

```bash
ollama pull qwen2.5:7b
```

In `config.py`:
```python
LLM_MODEL = "qwen2.5:7b"
```

In `agent.py`, swap `ChatOpenAI` for `ChatOllama`:
```python
from langchain_ollama import ChatOllama
llm = ChatOllama(model=LLM_MODEL, temperature=0.1)
```

---

## Roadmap

- [ ] Dynamic PDF ingestion via Streamlit UI ✅
- [ ] Multi-session support per user ✅
- [ ] Drug comparison skill
- [ ] Dosing calculator tool
- [ ] Contraindication checker
- [ ] Hybrid search (semantic + BM25)
- [ ] Docker Compose for one-command startup

---
