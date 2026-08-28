"""
Unit tests for backend.database.

Input-validation branches (empty/non-string queries) are tested
directly, since they run before any Neo4j session is opened. The
Neo4j-touching branches are tested with the driver mocked out, so
these tests do not require a live database connection - only a
working .env file for backend.config to import successfully (see
tests/test_chatbot.py for why that import-time dependency exists).

Run with:

    pytest tests/test_database.py -v
"""

# ------------------------------------------------------------------
# DATABASE TEST SUITE
# Covers input validation directly and Neo4j-touching branches with the driver mocked.
# ------------------------------------------------------------------

from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from backend.database import run_query, verify_neo4j_connection


# ------------------------------------------------------------------
# INPUT VALIDATION GUARDS
# run_query() must raise ValueError before ever opening a Neo4j session.
# ------------------------------------------------------------------
def test_run_query_rejects_empty_string():
    with pytest.raises(ValueError):
        run_query("")


def test_run_query_rejects_whitespace_only_string():
    with pytest.raises(ValueError):
        run_query("   ")


def test_run_query_rejects_non_string_input():
    with pytest.raises(ValueError):
        run_query(None)


# ------------------------------------------------------------------
# RUN_QUERY RETURNS DATAFRAME
# With the driver patched, run_query() must convert records to a DataFrame.
# ------------------------------------------------------------------
@patch("backend.database.neo4j_driver")
def test_run_query_returns_dataframe_of_records(mock_driver):
    mock_record_1 = {"Gene": "COL1A1", "Correlation": 0.81}
    mock_record_2 = {"Gene": "FN1", "Correlation": 0.77}

    mock_session = MagicMock()
    mock_session.run.return_value = [
        mock_record_1,
        mock_record_2,
    ]
    mock_driver.session.return_value.__enter__.return_value = (
        mock_session
    )

    results = run_query(
        "MATCH (g:Gene) RETURN g.name AS Gene"
    )

    assert isinstance(results, pd.DataFrame)
    assert len(results) == 2
    assert list(results["Gene"]) == ["COL1A1", "FN1"]


# ------------------------------------------------------------------
# CONNECTION CHECK - SUCCESS
# verify_neo4j_connection() must return True when a record is returned.
# ------------------------------------------------------------------
@patch("backend.database.neo4j_driver")
def test_verify_neo4j_connection_returns_true_on_success(
    mock_driver,
):
    mock_result = MagicMock()
    mock_result.single.return_value = {"connection_test": 1}

    mock_session = MagicMock()
    mock_session.run.return_value = mock_result
    mock_driver.session.return_value.__enter__.return_value = (
        mock_session
    )

    assert verify_neo4j_connection() is True


# ------------------------------------------------------------------
# CONNECTION CHECK - FAILURE
# verify_neo4j_connection() must return False when no record is returned.
# ------------------------------------------------------------------
@patch("backend.database.neo4j_driver")
def test_verify_neo4j_connection_returns_false_when_no_record(
    mock_driver,
):
    mock_result = MagicMock()
    mock_result.single.return_value = None

    mock_session = MagicMock()
    mock_session.run.return_value = mock_result
    mock_driver.session.return_value.__enter__.return_value = (
        mock_session
    )

    assert verify_neo4j_connection() is False
