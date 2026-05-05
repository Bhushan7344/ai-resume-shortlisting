# Resume Shortlisting Agentic Capstone

## Problem

Hiring teams often receive large volumes of resumes per role. Manual review is slow, error-prone, and inconsistent across reviewers. Matching candidate evidence to structured job requirements and applicant records spreads effort across unread PDFs and separate systems (ATS, spreadsheets).

## Why it matters

Faster, traceable shortlisting frees recruiters for higher-value screening, reduces unconscious bias drift from inconsistent rubrics, and improves auditability through structured rationales tied to retrieved document evidence and ATS rows.

## Solution (high level)

A **LangGraph** workflow classifies intent, chooses among **direct answer**, **RAG retrieval**, or **tool calls** against a lightweight SQLite ATS stub, then emits a **validated JSON** final response suitable for dashboards or downstream automation.

```mermaid
flowchart TD
  q[User_query] --> intent[intent_classification]
  intent --> decide[decision_node]
  decide -->|retrieve| rag[retrieval_node]
  decide -->|tool| tools[tool_node]
  decide -->|direct| resp[response_generator]
  rag --> resp
  tools --> resp
  resp --> out[final_JSON]
```

## Setup

```bash
cd resume-shortlisting-capstone
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
# Ensure Ollama is running locally; default model name matches rag-assignment-style `mistral`
```

## CLI quickstart

```bash
ollama pull mistral           # or set OLLAMA_MODEL to another pulled tag
resume-capstone seed-ats
resume-capstone ingest --clear           # embeddings default to HF if no OPENAI_API_KEY for embeds
resume-capstone ask "List JOB-001 applicants" -v
```

- `resume-capstone version` prints the package version.
- LangGraph chat nodes call **Ollama** (`ChatOllama`), matching [rag-assignment](../rag-assignment). Embeddings remain configurable: Hugging Face by default without `OPENAI_API_KEY`, or OpenAI when keys and `EMBEDDING_PROVIDER=openai`.
- See [docs/test_queries.md](docs/test_queries.md) for grading-style retrieval / tool / direct prompts.

### Environment

| Variable | Purpose |
| --- | --- |
| `OLLAMA_BASE_URL` | Ollama API (default `http://localhost:11434`) |
| `OLLAMA_MODEL` | Ollama model tag (`ollama pull …`); default `mistral` |
| `OPENAI_API_KEY` | Only if `EMBEDDING_PROVIDER=openai` for embeddings |
| `EMBEDDING_PROVIDER` | `openai` (default when key present) or `huggingface` |
| `CHROMA_PERSIST_DIR` | Vector store path (default `data/chroma`) |
| `ATS_DB_PATH` | SQLite ATS stub (default `data/ats/ats.sqlite3`) |

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## Repository layout

- `src/resume_capstone/` — package (graph, RAG, tools, schemas, CLI)
- `data/raw/` — place PDF/text resumes and job descriptions for indexing
- `docs/test_queries.md` — grading-style example queries (retrieval / tool / direct)

## License

Educational / capstone use.
