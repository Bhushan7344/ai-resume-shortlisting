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
# Set OPENAI_API_KEY in .env
```

Full CLI usage, ingest, sample queries, and tests are documented in later sections after implementation commits.

## Repository layout

- `src/resume_capstone/` — package (graph, RAG, tools, schemas, CLI)
- `data/raw/` — place PDF/text resumes and job descriptions for indexing
- `docs/test_queries.md` — grading-style example queries (retrieval / tool / direct)

## License

Educational / capstone use.
