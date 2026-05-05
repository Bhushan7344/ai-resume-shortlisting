# Representative test queries

Run after `resume-capstone seed-ats` and `resume-capstone ingest --clear`:

```bash
# Ollama must be serving the model named in OLLAMA_MODEL (.env.example)
resume-capstone ask "Which core skills does the JOB-001 posting emphasize?"
resume-capstone ask "Which resumes in the knowledge base mention Kubernetes?" -v
resume-capstone ask "List applicants for JOB-001 from the ATS stub."
resume-capstone ask "What fields appear in FinalResponse JSON when you summarize matches?"
resume-capstone ask "Hello — what do you optimize for recruiters?"
```

## Categories

### Retrieval-heavy

| Query | Expected behavior |
| --- | --- |
| Ask about JOB-001 must-have stack | Routed to `retrieve`, cites `job_JOB-001_jd.txt` snippets |
| Ask which resume mentions Kafka/Kubernetes | Routed to `retrieve`, cites resume text files |

### Tool-heavy

| Query | Expected behavior |
| --- | --- |
| List JOB-001 applicants | Routed to `tool` (`ats_list_applicants`), includes CAND-001/002 |

### Direct / meta

| Query | Expected behavior |
| --- | --- |
| Explain FinalResponse schema | Routed to `direct`, LLM answers from prompt knowledge |
| Greeting | Routed to `direct`, concise capability overview |
