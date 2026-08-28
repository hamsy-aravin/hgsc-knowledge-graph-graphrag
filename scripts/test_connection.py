# ------------------------------------------------------------------
# MANUAL NEO4J SMOKE TEST
# Local sanity check with hardcoded credentials - do not commit this file as-is.
# ------------------------------------------------------------------

from neo4j import GraphDatabase

# ------------------------------------------------------------------
# OPEN DRIVER CONNECTION
# Connects to the local Neo4j instance.
# ------------------------------------------------------------------
driver = GraphDatabase.driver(
    "bolt://127.0.0.1:7687",
    auth=("neo4j", "Password")
)

# ------------------------------------------------------------------
# RUN QUERY
# Runs a single read query and prints the resulting relationship count.
# ------------------------------------------------------------------
with driver.session(database="neo4j") as session:
    result = session.run("""
        MATCH (:TumourSample)-[r:HAS_EXPRESSION]->(:Gene)
        RETURN count(r) AS expression_links
    """)

    print("Expression relationships:", result.single()["expression_links"])

driver.close()