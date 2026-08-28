# ------------------------------------------------------------------
# MODULE OVERVIEW
# Defence-in-depth layer rejecting anything but read-only Cypher
# before execution.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# IMPORTS
# Re for the pattern-based checks below.
# ------------------------------------------------------------------
import re


# ------------------------------------------------------------------
# FORBIDDEN OPERATIONS
# Regex patterns for every write, admin, or procedure-call keyword to reject.
# ------------------------------------------------------------------
FORBIDDEN_PATTERNS = {
    "CREATE": r"\bCREATE\b",
    "MERGE": r"\bMERGE\b",
    "DELETE": r"\bDELETE\b",
    "DETACH DELETE": r"\bDETACH\s+DELETE\b",
    "SET": r"\bSET\b",
    "REMOVE": r"\bREMOVE\b",
    "DROP": r"\bDROP\b",
    "LOAD CSV": r"\bLOAD\s+CSV\b",
    "ALTER": r"\bALTER\b",
    "GRANT": r"\bGRANT\b",
    "DENY": r"\bDENY\b",
    "REVOKE": r"\bREVOKE\b",
    "CALL": r"\bCALL\b",
    "USE": r"\bUSE\b",
    "TERMINATE": r"\bTERMINATE\b",
    "START": r"\bSTART\b",
    "STOP": r"\bSTOP\b",
}

# ------------------------------------------------------------------
# ALLOWED QUERY STARTS
# The only clause keywords a generated query may start with.
# ------------------------------------------------------------------
ALLOWED_QUERY_STARTS = (
    "MATCH ",
    "OPTIONAL MATCH "
)


# ------------------------------------------------------------------
# CYPHER VALIDATION
# Rejects any query that isn't a single read-only MATCH...RETURN statement.
# ------------------------------------------------------------------
def validate_cypher(query: str) -> tuple[bool, str]:
    """
    Validate that the generated Cypher query is non-empty,
    contains one read-only statement and contains no
    forbidden operations.
    """

    if not isinstance(query, str) or not query.strip():
        return (
            False,
            "The generated Cypher query is empty."
        )

    normalised_query = re.sub(
        r"\s+",
        " ",
        query
    ).strip()

    if normalised_query == "SCHEMA_NOT_SUPPORTED":
        return (
            False,
            "The question is not supported by the graph schema."
        )

    if ";" in normalised_query:
        return (
            False,
            "Semicolons and multiple Cypher statements "
            "are not permitted."
        )

    for operation, pattern in FORBIDDEN_PATTERNS.items():
        if re.search(
            pattern,
            normalised_query,
            flags=re.IGNORECASE
        ):
            return (
                False,
                f"Forbidden Cypher operation detected: "
                f"{operation}"
            )

    if not normalised_query.upper().startswith(
        ALLOWED_QUERY_STARTS
    ):
        return (
            False,
            "The query does not begin with a permitted "
            "read-only Cypher clause."
        )

    if not re.search(
        r"\bRETURN\b",
        normalised_query,
        flags=re.IGNORECASE
    ):
        return (
            False,
            "The query does not contain a RETURN clause."
        )

    return (
        True,
        "Query passed validation."
    )