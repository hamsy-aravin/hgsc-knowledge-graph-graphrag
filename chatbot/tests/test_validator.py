"""
Unit tests for backend.validator.validate_cypher.

validate_cypher() is a pure function (no Neo4j or OpenAI calls),
so it can be tested directly with no mocking and no network access.

Run with:

    pytest tests/test_validator.py -v
"""

# ------------------------------------------------------------------
# CYPHER VALIDATOR TEST SUITE
# Covers every branch of validate_cypher(), from rejection to acceptance.
# ------------------------------------------------------------------

from backend.validator import validate_cypher


# ------------------------------------------------------------------
# REJECTS EMPTY/MALFORMED INPUT
# Blank, whitespace-only and non-string queries must fail before any check.
# ------------------------------------------------------------------
def test_rejects_empty_string():
    passed, message = validate_cypher("")
    assert passed is False
    assert "empty" in message.lower()


def test_rejects_whitespace_only():
    passed, message = validate_cypher("   \n\t  ")
    assert passed is False


def test_rejects_non_string_input():
    passed, message = validate_cypher(None)
    assert passed is False


# ------------------------------------------------------------------
# REJECTS SCHEMA_NOT_SUPPORTED SENTINEL
# The sentinel string must itself fail validation as defensive handling.
# ------------------------------------------------------------------
def test_rejects_schema_not_supported_sentinel():
    """
    In the live pipeline (backend.chatbot.ask_hgsoc_graph), the
    SCHEMA_NOT_SUPPORTED sentinel is intercepted before
    validate_cypher() is ever called. This test exercises the
    validator's own defensive handling of that sentinel directly,
    in case it is ever invoked outside that pipeline (e.g. from a
    script or a future caller).
    """

    passed, message = validate_cypher("SCHEMA_NOT_SUPPORTED")
    assert passed is False
    assert "schema" in message.lower()


# ------------------------------------------------------------------
# REJECTS STATEMENT STACKING
# A semicolon-separated second statement must be rejected.
# ------------------------------------------------------------------
def test_rejects_multiple_statements_with_semicolon():
    query = (
        "MATCH (g:Gene) RETURN g.name; "
        "MATCH (p:Protein) RETURN p.symbol"
    )
    passed, message = validate_cypher(query)
    assert passed is False
    assert "semicolon" in message.lower()


# ------------------------------------------------------------------
# REJECTS WRITE OPERATIONS
# Every Cypher keyword capable of mutating graph state must be rejected.
# ------------------------------------------------------------------
def test_rejects_write_operations():
    write_queries = [
        "CREATE (g:Gene {name: 'TEST'}) RETURN g",
        "MATCH (g:Gene) SET g.name = 'TEST' RETURN g",
        "MATCH (g:Gene) DELETE g",
        "MATCH (g:Gene) DETACH DELETE g",
        "MERGE (g:Gene {name: 'TEST'}) RETURN g",
        "MATCH (g:Gene) REMOVE g.name RETURN g",
        "DROP INDEX gene_name_index",
        "LOAD CSV FROM 'file:///x.csv' AS row RETURN row",
        "CALL db.labels()",
    ]

    for query in write_queries:
        passed, message = validate_cypher(query)
        assert passed is False, f"Expected rejection for: {query}"


# ------------------------------------------------------------------
# REJECTS QUERIES NOT STARTING WITH MATCH
# A query that doesn't begin with MATCH/OPTIONAL MATCH must be rejected.
# ------------------------------------------------------------------
def test_rejects_query_not_starting_with_match():
    passed, message = validate_cypher(
        "RETURN 1 AS connection_test"
    )
    assert passed is False
    assert "read-only" in message.lower()


# ------------------------------------------------------------------
# REJECTS MISSING RETURN CLAUSE
# A query with no RETURN clause must be rejected.
# ------------------------------------------------------------------
def test_rejects_query_missing_return_clause():
    passed, message = validate_cypher(
        "MATCH (g:Gene) WHERE g.name = 'TP53'"
    )
    assert passed is False
    assert "return" in message.lower()


# ------------------------------------------------------------------
# ACCEPTS VALID MATCH QUERY
# A well-formed, single-statement, read-only MATCH...RETURN query must pass.
# ------------------------------------------------------------------
def test_accepts_valid_read_only_match_query():
    query = """
        MATCH (g:Gene)-[r:CORRELATED_WITH]->
              (:Metric {name: "sqrt_stiffness_kpa"})
        WHERE r.pearson_r IS NOT NULL
        RETURN g.name AS Gene, r.pearson_r AS Correlation
        ORDER BY Correlation DESC
        LIMIT 20
    """

    passed, message = validate_cypher(query)
    assert passed is True
    assert message == "Query passed validation."


# ------------------------------------------------------------------
# ACCEPTS VALID OPTIONAL MATCH QUERY
# An OPTIONAL MATCH...RETURN query is also a valid read-only form.
# ------------------------------------------------------------------
def test_accepts_valid_optional_match_query():
    query = (
        "OPTIONAL MATCH (s:TumourSample) "
        "RETURN s.sample_id AS Sample"
    )

    passed, message = validate_cypher(query)
    assert passed is True


# ------------------------------------------------------------------
# WORD-BOUNDARY REGRESSION GUARD
# Property names merely containing a forbidden keyword must not be rejected.
# ------------------------------------------------------------------
def test_forbidden_pattern_word_boundaries_do_not_false_positive():
    """
    Regression test for the word-boundary regexes in
    FORBIDDEN_PATTERNS: property names or aliases that merely
    contain a forbidden keyword as a substring (e.g. "Offset")
    must not be rejected.
    """

    query = (
        "MATCH (s:TumourSample) "
        "RETURN s.sample_id AS SampleOffset"
    )

    passed, message = validate_cypher(query)
    assert passed is True
