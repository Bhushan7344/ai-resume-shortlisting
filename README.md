# Resume Shortlisting Agentic Capstone

This project is an **agentic assistant** that automates pieces of recruiter-style work: understanding a question, pulling evidence from unstructured documents (**RAG**), querying structured applicant data (**tools** / ATS stub), and returning **validated JSON** with optional ranked candidates and traceability. It is built with **LangGraph** (explicit graph, shared state, conditional routing) and a local **Ollama** LLM.

---

## Problem

Hiring teams often receive large volumes of resumes per role. Manual review is slow, error-prone, and inconsistent across reviewers. Evidence about fit is spread across **PDFs/text**, **job descriptions**, and **structured systems** (ATS, spreadsheets), so answering even simple questions requires context switching.

## Why it matters

Faster, traceable shortlisting frees recruiters for higher-value screening, supports more consistent rubrics, and improves auditability when every answer can point to **retrieved text** and **ATS rows** instead of opaque free-form prose only.

## What this submission demonstrates (mapping to the brief)

| Requirement | How it is implemented here |
| --- | --- |
| **LangGraph workflow** | [`src/resume_capstone/graph/graph.py`](src/resume_capstone/graph/graph.py) compiles a graph: intent → decision → (retrieve **or** tool **or** direct) → response. |
| **Shared state** | [`GraphState`](src/resume_capstone/graph/state.py) carries `user_query`, `intent_payload`, `decision_payload`, `retrieval_context`, `tool_results`, `final_response`, `trace_steps`. |
| **Conditional routing** | [`route_after_decision`](src/resume_capstone/graph/graph.py) branches on `decision_payload.action` ∈ `retrieve` \| `tool` \| `direct`. |
| **Structured outputs** | Pydantic models under [`schemas/`](src/resume_capstone/schemas/) for intent, decision, tool I/O, and final answer; nodes use `with_structured_output(...)`. |
| **RAG** | Ingest PDF/txt → chunk (fixed or recursive) → embeddings → **Chroma**; retrieval in [`retrieval_node`](src/resume_capstone/graph/nodes/retrieval.py) and optional [`rag_retrieve`](src/resume_capstone/tools/execute.py) tool. |
| **Non-retrieval tools** | SQLite **ATS stub** ([`data/ats/seed.sql`](data/ats/seed.sql)) + `ats_list_applicants` / `ats_get_candidate` via [`tools/execute.py`](src/resume_capstone/tools/execute.py). |
| **Traceability** | Each node appends [`TraceStep`](src/resume_capstone/schemas/trace.py) payloads to `trace_steps`; CLI `--verbose` prints them. |

---

## How resume shortlisting is achieved

“Shortlisting” here means: given a natural-language question about jobs, resumes, or applicants, the system **gathers grounding** (from vector search and/or ATS), then produces a **`FinalResponse`** JSON with `answer_text` and optionally `ranked_candidates[]` (ids, summaries, stub scores, evidence pointers).

High-level flow:

```mermaid
flowchart LR
  subgraph ingest [Offline_ingest]
    docs[PDFs_txt_JDs]
    chunk[chunking]
    emb[embeddings]
    chroma[chroma_store]
    docs --> chunk --> emb --> chroma
  end
  subgraph online [Online_ask_graph]
    q[user_query]
    intent[intent_classification]
    decide[decision_router]
    RAG[retrieval_node]
    T[tool_node]
    gen[response_generator]
    json[FinalResponse_JSON]
    q --> intent --> decide
    decide -->|"retrieve"| RAG --> gen
    decide -->|"tool"| T --> gen
    decide -->|"direct"| gen
    gen --> json
  end
  chroma --> RAG
```

1. **Ingest** (CLI `ingest`): documents under [`data/raw/`](data/raw/) are loaded ([`rag/ingest.py`](src/resume_capstone/rag/ingest.py)), split with either **fixed** or **recursive** chunking ([`rag/chunking.py`](src/resume_capstone/rag/chunking.py)), embedded, and written to a persisted Chroma collection ([`rag/store.py`](src/resume_capstone/rag/store.py), [`rag/pipeline.py`](src/resume_capstone/rag/pipeline.py)).
2. **Intent** ([`graph/nodes/intent.py`](src/resume_capstone/graph/nodes/intent.py)): classifies the question (e.g. ATS lookup vs resume question vs smalltalk). Short greetings route through a **small deterministic rule** so local models do not mislabel them as “compare candidates”.
3. **Decision** ([`graph/nodes/decision.py`](src/resume_capstone/graph/nodes/decision.py)): chooses `retrieve` (use the graph’s built-in RAG step), `tool` (call ATS or `rag_retrieve`), or `direct` (answer from the model without extra data when appropriate).
4. **Retrieval** ([`graph/nodes/retrieval.py`](src/resume_capstone/graph/nodes/retrieval.py)): runs **top‑K** similarity search over Chroma and passes a single `retrieval_context` string downstream.
5. **Tools** ([`graph/nodes/tool_node.py`](src/resume_capstone/graph/nodes/tool_node.py) + [`tools/execute.py`](src/resume_capstone/tools/execute.py)): executes named tools with **structured arguments** and records a `ToolEnvelope` in state.
6. **Response** ([`graph/nodes/response.py`](src/resume_capstone/graph/nodes/response.py)): merges intent, retrieval excerpt, and tool JSON into one structured `FinalResponse`. For **smalltalk / meta** intents without grounded context, `ranked_candidates` is cleared so the model cannot fabricate fake applicant rows.

The **CLI** [`ask`](src/resume_capstone/cli.py) command runs one full graph invocation and prints the final JSON (and optional trace).

---

## Codebase structure

```
resume-shortlisting-capstone/
├── pyproject.toml              # Package metadata, console script resume-capstone
├── requirements.txt            # Pip mirror of runtime deps
├── .env.example                # Ollama + optional OpenAI embeddings
├── README.md                   # This file
├── data/
│   ├── raw/                    # JDs/resumes (txt/pdf) to index
│   └── ats/
│       └── seed.sql            # SQLite schema + seed rows (jobs, candidates, applications)
├── docs/
│   └── test_queries.md         # Example prompts: retrieval / tool / direct
├── src/resume_capstone/
│   ├── cli.py                  # Typer: seed-ats, ingest, ask
│   ├── config.py               # Settings from environment
│   ├── paths.py                # REPO_ROOT (stable path to data/ from any CWD)
│   ├── llm.py                  # ChatOllama (local LLM)
│   ├── schemas/                # Pydantic contracts + trace types + validation helpers
│   ├── graph/
│   │   ├── graph.py            # Builds and compiles the LangGraph
│   │   ├── state.py            # GraphState TypedDict
│   │   ├── trace_util.py       # Appends TraceStep rows
│   │   └── nodes/              # One module per graph node (intent, decision, …)
│   ├── rag/
│   │   ├── ingest.py           # Load pdf/txt/md
│   │   ├── chunking.py         # Fixed vs recursive splitting
│   │   ├── store.py            # Chroma-backed VectorStoreRepository
│   │   ├── embeddings_factory.py   # Cached embedding client (HF or OpenAI)
│   │   └── pipeline.py        # ingest_default_data_folder, retrieve_top_k
│   └── tools/
│       ├── ats_db.py           # SQLite read helpers + seed on first use
│       ├── rag_tool.py         # Semantic search packaged as retrieval output
│       └── execute.py          # Dispatcher: ats_* and rag_retrieve
└── tests/                      # Pytest: schemas, chunking, ATS, tools, repo paths
```

**Design intent:** `graph/` is orchestration-only; **`rag/`** owns chunking/store/query; **`tools/`** own imperative side effects; **`schemas/`** own the assignment’s JSON contracts so evaluators can read one folder to understand I/O shapes.

---

## Running it

### Setup

```bash
cd resume-shortlisting-capstone
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
# Ensure Ollama is running; default chat model env matches rag-assignment-style mistral
```

### CLI quickstart

```bash
ollama pull mistral           # or set OLLAMA_MODEL to another pulled tag
resume-capstone seed-ats
resume-capstone ingest --clear           # embeddings default to HF if no OPENAI_API_KEY for embeds
resume-capstone ask "List JOB-001 applicants" -v
```

- **`resume-capstone version`** prints the package version.
- LangGraph chat nodes call **Ollama** (`ChatOllama` in [`llm.py`](src/resume_capstone/llm.py)).
- Embeddings: **Hugging Face** locally by default without `OPENAI_API_KEY`; set `EMBEDDING_PROVIDER=openai` plus a key if you prefer OpenAI embeddings.
- Representative prompts (retrieval / tool / direct) live in [**docs/test_queries.md**](docs/test_queries.md).

### Environment

| Variable | Purpose |
| --- | --- |
| `OLLAMA_BASE_URL` | Ollama API (default `http://localhost:11434`) |
| `OLLAMA_MODEL` | Served model tag (default `mistral`) |
| `OPENAI_API_KEY` | Only if `EMBEDDING_PROVIDER=openai` for embeddings |
| `EMBEDDING_PROVIDER` | `openai` (when key present in config resolver) or `huggingface` |
| `CHROMA_PERSIST_DIR` | Vector store path (default `data/chroma`) |
| `ATS_DB_PATH` | SQLite ATS stub (default `data/ats/ats.sqlite3`) |

### Tests

```bash
pip install -e ".[dev]"
pytest
```

---

