# HGSOC Knowledge Graph Chatbot

A schema-grounded, GraphRAG-style question-answering system over a
Neo4j knowledge graph of High-Grade Serous Ovarian Carcinoma
(HGSOC) tumour data. Natural-language biological questions are
converted to read-only Cypher by an OpenAI model, validated,
executed against Neo4j, and interpreted back into a grounded,
cautious scientific answer — all served through a Streamlit chat
interface.

This app is the second stage of the dissertation project: the
knowledge graph itself (schema, node/relationship construction) is
built from the notebooks and scripts in the parent `Final Project`
folder; this `chatbot/` package is the OpenAI + Streamlit layer on
top of it.

## Architecture

```
question (Streamlit chat)
    │
    ▼
backend.chatbot.ask_hgsoc_graph()
    │
    ├── backend.cypher_generator.generate_cypher()   → OpenAI: NL question → Cypher
    ├── backend.validator.validate_cypher()          → reject any non-read-only query
    ├── backend.database.run_query()                 → execute against Neo4j
    └── backend.answer_generator.generate_biological_answer()
                                                       → OpenAI: results → grounded answer
```

| Module | Responsibility |
|---|---|
| `backend/config.py` | Loads `.env`, validates required secrets, creates the shared OpenAI client and Neo4j driver. |
| `backend/schema.py` | `GRAPH_SCHEMA` — the single source of truth for node labels, relationships and valid property values. |
| `backend/prompts.py` | System prompts for Cypher generation and answer generation, both built from `GRAPH_SCHEMA`. |
| `backend/cypher_generator.py` | Converts a question into Cypher via the OpenAI Responses API. |
| `backend/validator.py` | Rejects any query that isn't a single read-only `MATCH`/`OPTIONAL MATCH` ... `RETURN` statement. |
| `backend/database.py` | Runs validated Cypher against Neo4j and returns a `pandas.DataFrame`. |
| `backend/answer_generator.py` | Turns the returned rows into a "Direct answer / Interpretation / Limitations" write-up, grounded only in the returned data. |
| `backend/chatbot.py` | Orchestrates the full pipeline and handles all failure modes. |
| `app.py` | Streamlit chat UI. |

## Setup

1. Create and activate a Python environment, then install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create a `.env` file in this directory (`chatbot/.env` — already
   git-ignored) with:

   ```
   OPENAI_API_KEY=...
   NEO4J_URI=...
   NEO4J_USERNAME=...
   NEO4J_PASSWORD=...
   ```

   All four variables are required — `backend/config.py` raises
   immediately on import if any are missing.

3. Run the app:

   ```bash
   streamlit run app.py
   ```

## Evaluation pipeline

The `evaluation/` package benchmarks the chatbot against 25 manually
written, gold-standard Cypher queries (`evaluation/manual_queries.py`)
covering five biological domains (tumour mechanics, clinical
outcomes, functional biology, treatment, immune microenvironment).

Run the full pipeline in order from this directory:

```bash
python -m evaluation.run_benchmark          # executes all 25 questions through the chatbot and the manual queries, saves generated_outputs.pkl / manual_outputs.pkl
python -m evaluation.create_review_table    # builds evaluation/outputs/chatbot_benchmark_review.csv with automated preliminary checks
python -m evaluation.fill_review_decisions  # uses an LLM reviewer to fill in schema/logic/grounding correctness columns
python -m evaluation.master_table           # produces dissertation-ready master tables and summaries in evaluation/outputs/
```

Inspect any single question in detail with:

```bash
python -m evaluation.inspect_question Q11
```

Shared paths (`PROJECT_ROOT`, `OUTPUT_DIR`) for the evaluation
scripts live in `evaluation/paths.py`.

## Tests

```bash
pytest tests/ -v
```

`tests/test_validator.py` exercises the Cypher validator directly
(pure function, no network access required). `tests/test_chatbot.py`
and `tests/test_database.py` mock the OpenAI and Neo4j calls, so
they don't need a live database or API quota — they still require a
`.env` file to be present for `backend/config.py` to import
successfully, but the values don't need to be real.

## Known limitations

- `backend/config.py` validates all four secrets together, so the
  OpenAI client and the Neo4j driver cannot currently be used
  independently of one another.
- The schema/question docs under `../docs/` predate the current
  graph schema and gold-standard queries in this package — see
  `schema.txt` for a note on this drift.
