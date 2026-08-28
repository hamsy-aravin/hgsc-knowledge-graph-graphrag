"""
Unit tests for backend.chatbot.ask_hgsoc_graph.

These tests mock every external call (OpenAI and Neo4j) so they run
offline and do not consume API quota. They exercise the pipeline's
control flow: input validation, the SCHEMA_NOT_SUPPORTED short
circuit, the validator short circuit, and the success path.

Because backend.config loads and validates OPENAI_API_KEY,
NEO4J_URI, NEO4J_USERNAME and NEO4J_PASSWORD at import time (the
same way app.py does), a working .env file must exist in the
chatbot/ project root before these tests can be collected - the
values do not need to be real, since every network call made with
them is mocked out below.

Run with:

    pytest tests/test_chatbot.py -v
"""

# ------------------------------------------------------------------
# CHATBOT PIPELINE TEST SUITE
# Covers the full ask_hgsoc_graph() pipeline with all external calls mocked.
# ------------------------------------------------------------------

from unittest.mock import patch

import pandas as pd
import pytest

from backend.chatbot import MAX_QUESTION_LENGTH, ask_hgsoc_graph


# ------------------------------------------------------------------
# REJECTS INVALID QUESTIONS
# Empty, whitespace-only, non-string and over-length questions must be rejected.
# ------------------------------------------------------------------
def test_rejects_empty_question():
    output = ask_hgsoc_graph("")

    assert output["success"] is False
    assert "enter a biological question" in output["error"].lower()


def test_rejects_whitespace_only_question():
    output = ask_hgsoc_graph("   ")

    assert output["success"] is False


def test_rejects_non_string_question():
    output = ask_hgsoc_graph(12345)

    assert output["success"] is False


def test_rejects_question_exceeding_max_length():
    too_long_question = "a" * (MAX_QUESTION_LENGTH + 1)

    output = ask_hgsoc_graph(too_long_question)

    assert output["success"] is False
    assert str(MAX_QUESTION_LENGTH) in output["error"]


# ------------------------------------------------------------------
# SCHEMA_NOT_SUPPORTED SHORT CIRCUIT
# The sentinel must skip validation and query execution entirely.
# ------------------------------------------------------------------
@patch("backend.chatbot.run_query")
@patch("backend.chatbot.validate_cypher")
@patch("backend.chatbot.generate_cypher")
def test_schema_not_supported_short_circuits_before_validation(
    mock_generate_cypher,
    mock_validate_cypher,
    mock_run_query,
):
    mock_generate_cypher.return_value = "SCHEMA_NOT_SUPPORTED"

    output = ask_hgsoc_graph(
        "How many patients own a pet cat?"
    )

    assert output["success"] is False
    assert output["cypher"] == "SCHEMA_NOT_SUPPORTED"
    mock_validate_cypher.assert_not_called()
    mock_run_query.assert_not_called()


# ------------------------------------------------------------------
# INVALID CYPHER SHORT CIRCUIT
# A failed validation must stop the pipeline before run_query() is called.
# ------------------------------------------------------------------
@patch("backend.chatbot.run_query")
@patch("backend.chatbot.validate_cypher")
@patch("backend.chatbot.generate_cypher")
def test_invalid_cypher_short_circuits_before_query_execution(
    mock_generate_cypher,
    mock_validate_cypher,
    mock_run_query,
):
    mock_generate_cypher.return_value = "DELETE (g:Gene)"
    mock_validate_cypher.return_value = (
        False,
        "Forbidden Cypher operation detected: DELETE",
    )

    output = ask_hgsoc_graph("Delete all genes")

    assert output["success"] is False
    assert output["validation_passed"] is False
    mock_run_query.assert_not_called()


# ------------------------------------------------------------------
# MOCKED SUCCESS PATH
# A valid query that passes validation must flow through to a grounded answer.
# ------------------------------------------------------------------
@patch("backend.chatbot.generate_biological_answer")
@patch("backend.chatbot.run_query")
@patch("backend.chatbot.validate_cypher")
@patch("backend.chatbot.generate_cypher")
def test_successful_pipeline_returns_grounded_answer(
    mock_generate_cypher,
    mock_validate_cypher,
    mock_run_query,
    mock_generate_biological_answer,
):
    mock_generate_cypher.return_value = (
        "MATCH (g:Gene)-[r:CORRELATED_WITH]->"
        "(:Metric {name: \"sqrt_stiffness_kpa\"}) "
        "RETURN g.name AS Gene, r.pearson_r AS Correlation"
    )
    mock_validate_cypher.return_value = (
        True,
        "Query passed validation.",
    )
    mock_run_query.return_value = pd.DataFrame(
        {
            "Gene": ["COL1A1", "FN1"],
            "Correlation": [0.81, 0.77],
        }
    )
    mock_generate_biological_answer.return_value = (
        "Direct answer\n\nCOL1A1 and FN1 were the most "
        "strongly correlated genes."
    )

    output = ask_hgsoc_graph(
        "Which genes are most positively correlated with "
        "tumour stiffness?"
    )

    assert output["success"] is True
    assert output["validation_passed"] is True
    assert isinstance(output["results"], pd.DataFrame)
    assert len(output["results"]) == 2
    assert "COL1A1" in output["answer"]
    assert output["runtime_seconds"] is not None
    assert output["runtime_seconds"] >= 0


# ------------------------------------------------------------------
# RUNTIME RECORDED ON FAILURE
# runtime_seconds must be populated even on the earliest failure path.
# ------------------------------------------------------------------
def test_runtime_seconds_is_recorded_even_on_failure():
    output = ask_hgsoc_graph("")

    assert output["runtime_seconds"] is not None
    assert output["runtime_seconds"] >= 0
