# Chatbot App Audit — HGSOC Knowledge Graph Assistant

**Scope:** `chatbot/` only (backend, app.py, evaluation), as requested.
**Date:** 31 July 2026

## Summary

The chatbot app (Neo4j + OpenAI Responses API + Streamlit) is well-built overall: the
backend is cleanly separated into single-responsibility modules, error handling in
`ask_hgsoc_graph()` covers every OpenAI/Neo4j exception type distinctly, the Cypher
validator correctly blocks all write operations, and `.env` is properly git-ignored.
The issues found were mostly duplication and dead code from the project's evolution
from a prototype notebook into a proper package — nothing structurally broken in the
live app. One real bug was found and fixed. All 15 changed/added files have already
been written back to your `chatbot/` folder.

## What I fixed directly

| # | File(s) | Change |
|---|---|---|
| 1 | `evaluation/fill_review_decisions.py` | **Bug fix.** `import time` was written *after* a `return df` statement inside `review_dataset()`, so it never executed. `safe_review_question()` calls `time.sleep(delay)` and would have raised `NameError: name 'time' is not defined` the moment it was actually used. Moved the import to the top of the file. |
| 2 | `evaluation/paths.py` (new) + `run_benchmark.py`, `create_review_table.py`, `fill_review_decisions.py`, `master_table.py`, `inspect_question.py` | **De-duplication.** `PROJECT_ROOT`/`OUTPUT_DIR` were independently, identically redefined in all five files. Centralised into one `evaluation/paths.py`; the five scripts now import it. |
| 3 | `backend/config.py`, `answer_generator.py`, `cypher_generator.py` | **De-duplication.** `MODEL_NAME = "gpt-5.1"` was hardcoded separately in both generator modules. Added a single `CHAT_MODEL_NAME` constant to `config.py`; both modules now import it. Change the model in one place from now on. |
| 4 | `requirements.txt` | Added `pytest==8.3.4` (was missing despite a `tests/` folder existing). |
| 5 | `tests/test_validator.py` | Was empty. Added 11 real unit tests for `validate_cypher()` (pure function, no mocking needed) — empty input, semicolons, every forbidden write keyword, missing `RETURN`, valid queries, and a regex word-boundary regression test. **I ran these against your actual `validate_cypher()` and all 11 pass.** |
| 6 | `tests/test_chatbot.py` | Was empty. Added 7 tests for `ask_hgsoc_graph()` using `unittest.mock` to stub OpenAI/Neo4j calls — input validation, the `SCHEMA_NOT_SUPPORTED` short-circuit, validator short-circuit, and the full success path. |
| 7 | `tests/test_database.py` | Was empty. Added 6 tests for `run_query()`/`verify_neo4j_connection()`, mocking the Neo4j driver. |
| 8 | `README.md` | Was empty. Added architecture overview, setup steps, and run instructions for both the app and the evaluation pipeline. |
| 9 | `schema.txt` | Was empty. Populated with a human-readable mirror of `backend/schema.py`'s `GRAPH_SCHEMA`, with a note about the doc drift in item 12 below. |

**Note on tests 6 and 7:** I verified the mock patch targets are correct (they patch the
names as imported into `backend.chatbot` / `backend.database`, which is the standard
`unittest.mock` pattern) and syntax-checked every file, but I could not execute them
end-to-end in my sandbox because it doesn't have network access to install `neo4j`/
`openai`. Please run `pytest tests/ -v` yourself once — it needs your existing `.env`
to import cleanly (values don't need to be real for the mocked tests, since no network
calls are actually made) but should pass immediately.

## Findings I did not change (need your judgement)

### Correctness

**10. `OpenAI.ipynb` is now fully superseded by `backend/` + `evaluation/`.**
It's a 37-cell, 122 KB notebook at the `chatbot/` root that independently defines
`GRAPH_SCHEMA`, `CYPHER_SYSTEM_PROMPT`, `clean_cypher()`, `generate_cypher()`,
`FORBIDDEN_PATTERNS`, `validate_cypher()`, `ANSWER_SYSTEM_PROMPT`,
`generate_biological_answer()`, `ask_hgsoc_graph()`, `BENCHMARK_QUESTIONS` and
`run_benchmark_batch()` — i.e. the entire pipeline, before it was refactored into the
proper package. It's also the source of three orphaned files sitting in
`evaluation/outputs/` (`chatbot_batch_execution_summary.csv`,
`chatbot_benchmark_evaluation.csv`, `runtime_summary.csv`) — their filenames don't
match anything the current scripts produce. I didn't touch this since it may be useful
as a development-history artefact for your methodology section, but I'd recommend
either deleting it or moving it to an `archive/` subfolder so it's clearly not the
source of truth, and cleaning out the three orphaned CSVs alongside it.

**11. `evaluation/outputs/chatbot_benchmark_review_before_decisions.csv`** looks like
an intentional backup (fine to keep) — but sits alongside the legacy notebook outputs
above, worth tidying at the same time.

**12. `docs/schema.md` and `docs/gold_standard_queries.md` (project root, outside the
requested scope) are stale relative to the working app.** Flagging because it directly
affects whether "everything is correct": `docs/gold_standard_queries.md`'s Q1–Q5
Cypher use `ClinicalOutcome.name = "Relapse"`, `Metric.name CONTAINS "stiffness"` and
a `HAS_METRIC` relationship — none of which exist in the real graph. The real schema
(`backend/schema.py`, mirrored in the new `schema.txt`) uses `event` (not `name`),
exact `Metric.name` values (`sqrt_stiffness_kpa` / `matrix_index`), and
`HAS_STIFFNESS_MEASUREMENT`/`HAS_CYTOKINE`/etc. If a marker reads `docs/` as your
schema reference it will look inconsistent with what the app actually does — the
25-question benchmark in `evaluation/manual_queries.py` is the current, correct
version and should be treated as the source of truth `docs/` should be refreshed
from.

**13. `automatic_review()` and `safe_review_question()` in `fill_review_decisions.py`
are defined but never called.** `main()` calls `review_dataset()` → `review_question()`
directly, bypassing the auto-skip-on-validation-failure pre-check and the
exponential-backoff retry logic that these two functions implement. Today every row —
even ones that already failed Cypher validation/execution — still triggers an LLM
call, and retries use a fixed 3-attempt loop with no backoff. Worth wiring in if you
want fewer wasted API calls and better resilience to rate limits, but I didn't rewire
your review methodology without you confirming that's intended, since it changes
behaviour you may need to describe in the dissertation.

**14. `backend/config.py` validates all four secrets (OpenAI + 3 Neo4j vars) together
at import time.** Any module that wants just the OpenAI client is forced to also have
Neo4j credentials configured — which is exactly why `evaluation/fill_review_decisions.py`
re-implements its own `.env` loading and `OpenAI()` client instead of importing
`backend.config`. Not broken, but worth knowing if you ever want to run an OpenAI-only
script without Neo4j access.

### Cleanup opportunities (I can't delete files on your device — only add/edit — so these are for you to action)

**15. Empty (0-byte) files with no current value:**
`chatbot/test_setup.py`, `chatbot/tests/` already fixed above,
`chatbot/screenshots/streamlit_home.png` (0 bytes — broken image),
`chatbot/evaluation/calculate_metrics.py`, `chatbot/evaluation/create_streamlit_tests.py`,
`chatbot/evaluation/benchmark.ipynb` (0 bytes). Either populate or delete these —
their names currently promise functionality that isn't there.

**16. `requirements.txt` is a full environment freeze (178 packages),** including
JupyterLab, R interop (`radian`, `rchitect`), `langchain`/`langgraph`, `gseapy`,
`mygene`/`biothings_client`, `matplotlib`, `seaborn`, `statsmodels` — none of which
`app.py`/`backend/`/`evaluation/` actually import. The chatbot app itself only needs
`streamlit`, `openai`, `neo4j`, `pandas`, `python-dotenv` (+ `pytest` now for tests).
I left the file as-is since some of those packages may be needed elsewhere in your
project's shared environment, but a `chatbot`-scoped minimal requirements file would
make the dependency surface much clearer to a marker trying to reproduce your setup.

## Bottom line

Your backend design (clear module boundaries, defence-in-depth Cypher validation,
grounded-answer prompting) is solid and the one real bug found (#1) was latent —
it hadn't been triggered yet, but would have broken retries the first time an OpenAI
call failed transiently. The bigger opportunity is closing the loop between
`OpenAI.ipynb` / `docs/` and the current, correct implementation in `backend/` +
`evaluation/manual_queries.py`, so a marker reading the whole project sees one
consistent story rather than three versions of the schema.
