# ------------------------------------------------------------------
# MODULE OVERVIEW
# Executes validated read-only Cypher against Neo4j and returns a
# pandas DataFrame.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# IMPORTS
# Pandas for results, Neo4j READ_ACCESS mode, and the shared driver.
# ------------------------------------------------------------------
import pandas as pd
from neo4j import READ_ACCESS

from backend.config import neo4j_driver


# ------------------------------------------------------------------
# CONNECTION HEALTH CHECK
# Confirms the Neo4j database is reachable before the app relies on it.
# ------------------------------------------------------------------
def verify_neo4j_connection() -> bool:
    """
    Test whether the Neo4j database is reachable.
    """

    with neo4j_driver.session(
        database="neo4j",
        default_access_mode=READ_ACCESS
    ) as session:
        result = session.run(
            "RETURN 1 AS connection_test"
        )

        record = result.single()

    return bool(
        record
        and record["connection_test"] == 1
    )


# ------------------------------------------------------------------
# QUERY EXECUTION
# Runs a validated read-only query and converts the results into a
# DataFrame.
# ------------------------------------------------------------------
def run_query(query: str) -> pd.DataFrame:
    """
    Run a read-only Cypher query and return the results
    as a pandas DataFrame.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError(
            "The Cypher query must be a non-empty string."
        )

    with neo4j_driver.session(
        database="neo4j",
        default_access_mode=READ_ACCESS
    ) as session:
        records = session.run(query)

        return pd.DataFrame(
            [dict(record) for record in records]
        )


# ------------------------------------------------------------------
# DRIVER SHUTDOWN
# Closes the shared Neo4j driver's connection pool.
# ------------------------------------------------------------------
def close_neo4j_driver() -> None:
    """
    Close the Neo4j driver.
    """

    neo4j_driver.close()