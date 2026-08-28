# ------------------------------------------------------------------
# STANDALONE DIAGNOSTIC SCRIPT
# Audits the live Neo4j graph against the documented schema and dissertation counts.
# ------------------------------------------------------------------

from neo4j import GraphDatabase
import os
from dotenv import load_dotenv
from pprint import pprint

# ---------------------------------------------------------
# 1. CONNECTION
# ---------------------------------------------------------

# ------------------------------------------------------------------
# NEO4J CONNECTION
# Loads credentials from .env and opens a live driver connection.
# ------------------------------------------------------------------

load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")

if not URI or not USER or not PASSWORD:
    raise ValueError(
        "Missing NEO4J_URI, NEO4J_USERNAME or NEO4J_PASSWORD in .env"
    )

driver = GraphDatabase.driver(
    URI,
    auth=(USER, PASSWORD)
)

driver.verify_connectivity()
print("Connected to Neo4j successfully.\n")


# ------------------------------------------------------------------
# QUERY HELPER
# Runs one Cypher query on the shared driver and returns its rows as dicts.
# ------------------------------------------------------------------

def run(query):
    with driver.session() as session:
        return [record.data() for record in session.run(query)]


# ------------------------------------------------------------------
# PRINT SECTION HEADING
# Prints a dashed section title to visually separate diagnostic output.
# ------------------------------------------------------------------

def heading(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


# ---------------------------------------------------------
# 2. NODE COUNTS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# DOCUMENTED NODE LABELS
# Counts nodes for each of the 13 documented node labels and sums them.
# ------------------------------------------------------------------

heading("NODE COUNTS")

node_labels = [
    "TumourSample",
    "Gene",
    "Protein",
    "Metric",
    "TissueStiffnessMeasurement",
    "ClinicalOutcome",
    "Survival",
    "Relapse",
    "GOTerm",
    "Drug",
    "TreatmentStatus",
    "Cytokine",
    "LeukocyteMarker",
]

node_counts = {}

for label in node_labels:
    result = run(f"MATCH (n:{label}) RETURN count(n) AS count")
    count = result[0]["count"]
    node_counts[label] = count
    print(f"{label:30s} {count:,}")

print(f"\nTOTAL FROM LABEL COUNTS: {sum(node_counts.values()):,}")


# ---------------------------------------------------------
# 3. RELATIONSHIP COUNTS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# DOCUMENTED RELATIONSHIP TYPES
# Counts relationships for each of the 12 documented types and sums them.
# ------------------------------------------------------------------

heading("RELATIONSHIP COUNTS")

relationship_types = [
    "HAS_EXPRESSION",
    "HAS_PROTEIN",
    "CORRELATED_WITH",
    "ANNOTATED_WITH",
    "HAS_STIFFNESS_MEASUREMENT",
    "MEASURES",
    "HAS_CLINICAL_OUTCOME",
    "INCLUDES",
    "RECEIVED_DRUG",
    "HAS_TREATMENT_STATUS",
    "HAS_CYTOKINE",
    "HAS_LEUKOCYTE",
]

rel_counts = {}

for rel_type in relationship_types:
    result = run(
        f"MATCH ()-[r:{rel_type}]->() RETURN count(r) AS count"
    )
    count = result[0]["count"]
    rel_counts[rel_type] = count
    print(f"{rel_type:30s} {count:,}")

print(f"\nTOTAL RELATIONSHIPS: {sum(rel_counts.values()):,}")


# ---------------------------------------------------------
# 4. ACTUAL GRAPH TOTALS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# UNDOCUMENTED SCHEMA CHECK
# Compares true graph-wide totals against the documented sums — open question, not yet resolved, if they mismatch (e.g. a possible undocumented "Stage" label or HAS_METRIC relationship).
# ------------------------------------------------------------------

heading("ACTUAL GRAPH TOTALS")

actual_nodes = run("MATCH (n) RETURN count(n) AS count")[0]["count"]
actual_relationships = run(
    "MATCH ()-[r]->() RETURN count(r) AS count"
)[0]["count"]

print(f"All nodes:         {actual_nodes:,}")
print(f"All relationships: {actual_relationships:,}")

print("\nExpected from dissertation:")
print("Nodes:             21,039")
print("Relationships:     631,677")

print("\nChecks:")
print("Node total correct:", actual_nodes == 21039)
print("Relationship total correct:", actual_relationships == 631677)


# ---------------------------------------------------------
# 5. IDENTIFY ALL METRIC NODES
# ---------------------------------------------------------

# ------------------------------------------------------------------
# METRIC NODES
# Lists every :Metric node's properties to flag any beyond the three documented.
# ------------------------------------------------------------------

heading("METRIC NODES — IMPORTANT")

metrics = run("""
MATCH (m:Metric)
RETURN
    m.name AS name,
    properties(m) AS properties
ORDER BY name
""")

pprint(metrics)

print("\nExpected documented metrics:")
print("- stiffness_kpa")
print("- sqrt_stiffness_kpa")
print("- matrix_index")
print("\nInvestigate anything else shown above.")


# ---------------------------------------------------------
# 6. CORRELATED_WITH SPLIT
# ---------------------------------------------------------

# ------------------------------------------------------------------
# CORRELATED_WITH SPLIT
# Breaks down CORRELATED_WITH edges by source-node label and target metric.
# ------------------------------------------------------------------

heading("CORRELATED_WITH BY SOURCE LABEL")

corr_split = run("""
MATCH (a)-[r:CORRELATED_WITH]->(m:Metric)
RETURN
    labels(a) AS source_labels,
    m.name AS metric,
    count(r) AS relationships
ORDER BY source_labels, metric
""")

pprint(corr_split)


# ---------------------------------------------------------
# 7. GENE CORRELATION EDGE PROPERTIES
# ---------------------------------------------------------

# ------------------------------------------------------------------
# GENE CORRELATION EDGE PROPERTIES
# Lists property keys on Gene->Metric edges to confirm statistical fields exist.
# ------------------------------------------------------------------

heading("GENE -> METRIC CORRELATED_WITH PROPERTY AUDIT")

gene_props = run("""
MATCH (:Gene)-[r:CORRELATED_WITH]->(:Metric)
UNWIND keys(r) AS property
RETURN property, count(*) AS relationships_with_property
ORDER BY property
""")

pprint(gene_props)

print("""
Expected gene edge properties should include approximately:
- pearson_r / correlation coefficient
- abs_corr
- p_value
- adj_p_value
- direction
- significant

Check your exact schema property names.
""")


# ---------------------------------------------------------
# 8. PROTEIN CORRELATION EDGE PROPERTIES
# ---------------------------------------------------------

# ------------------------------------------------------------------
# PROTEIN CORRELATION EDGE PROPERTIES
# Checks that protein correlation edges carry no p-value/significance fields.
# ------------------------------------------------------------------

heading("PROTEIN -> METRIC CORRELATED_WITH PROPERTY AUDIT")

protein_props = run("""
MATCH (:Protein)-[r:CORRELATED_WITH]->(:Metric)
UNWIND keys(r) AS property
RETURN property, count(*) AS relationships_with_property
ORDER BY property
""")

pprint(protein_props)

print("""
Expected protein edge properties:
- correlation coefficient
- absolute correlation

There should NOT currently be p-value / adjusted p-value /
significance fields if your dissertation description is correct.
""")


# ---------------------------------------------------------
# 9. VERIFY EXACT GENE / PROTEIN CORRELATION COUNTS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# EXACT CORRELATION COUNTS
# Checks Gene/Protein CORRELATED_WITH edge counts against dissertation figures.
# ------------------------------------------------------------------

heading("GENE / PROTEIN CORRELATION COUNTS")

gene_corr = run("""
MATCH (:Gene)-[r:CORRELATED_WITH]->(:Metric)
RETURN count(r) AS count
""")[0]["count"]

protein_corr = run("""
MATCH (:Protein)-[r:CORRELATED_WITH]->(:Metric)
RETURN count(r) AS count
""")[0]["count"]

print(f"Gene CORRELATED_WITH:    {gene_corr:,}")
print(f"Protein CORRELATED_WITH: {protein_corr:,}")
print(f"Combined:                {gene_corr + protein_corr:,}")

print("\nExpected:")
print("Gene = 1,116")
print("Protein = 1,564")
print("Combined = 2,680")

print("\nChecks:")
print("Gene correct:", gene_corr == 1116)
print("Protein correct:", protein_corr == 1564)
print("Combined correct:", gene_corr + protein_corr == 2680)


# ---------------------------------------------------------
# 10. DUPLICATE KEY CHECKS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# DUPLICATE KEY CHECKS
# Finds any business-key value shared by more than one node of the same type.
# ------------------------------------------------------------------

heading("DUPLICATE KEY CHECKS")

duplicate_queries = {
    "TumourSample.sample_id": """
        MATCH (n:TumourSample)
        WITH n.sample_id AS key, count(*) AS n
        WHERE key IS NOT NULL AND n > 1
        RETURN key, n
        ORDER BY n DESC
    """,

    "Gene.name": """
        MATCH (n:Gene)
        WITH n.name AS key, count(*) AS n
        WHERE key IS NOT NULL AND n > 1
        RETURN key, n
        ORDER BY n DESC
    """,

    "Protein.symbol": """
        MATCH (n:Protein)
        WITH n.symbol AS key, count(*) AS n
        WHERE key IS NOT NULL AND n > 1
        RETURN key, n
        ORDER BY n DESC
    """,

    "Metric.name": """
        MATCH (n:Metric)
        WITH n.name AS key, count(*) AS n
        WHERE key IS NOT NULL AND n > 1
        RETURN key, n
        ORDER BY n DESC
    """,

    "GOTerm.id": """
        MATCH (n:GOTerm)
        WITH n.id AS key, count(*) AS n
        WHERE key IS NOT NULL AND n > 1
        RETURN key, n
        ORDER BY n DESC
    """,
}

for name, query in duplicate_queries.items():
    rows = run(query)

    print(f"\n{name}")
    if rows:
        pprint(rows)
    else:
        print("PASS — no duplicates found")


# ---------------------------------------------------------
# 11. MISSING IDENTIFIER / REQUIRED PROPERTY CHECKS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# MISSING REQUIRED PROPERTY CHECKS
# Counts nodes missing their required identifying property.
# ------------------------------------------------------------------

heading("MISSING KEY PROPERTY CHECKS")

missing_queries = {
    "TumourSample missing sample_id": """
        MATCH (n:TumourSample)
        WHERE n.sample_id IS NULL
        RETURN count(n) AS count
    """,

    "Gene missing name": """
        MATCH (n:Gene)
        WHERE n.name IS NULL
        RETURN count(n) AS count
    """,

    "Protein missing symbol": """
        MATCH (n:Protein)
        WHERE n.symbol IS NULL
        RETURN count(n) AS count
    """,

    "Metric missing name": """
        MATCH (n:Metric)
        WHERE n.name IS NULL
        RETURN count(n) AS count
    """,
}

for name, query in missing_queries.items():
    count = run(query)[0]["count"]
    print(f"{name:40s} {count}")


# ---------------------------------------------------------
# 12. ORPHAN NODE CHECKS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# ORPHAN NODE CHECKS
# Counts nodes of each type with no relationships at all.
# ------------------------------------------------------------------

heading("ORPHAN NODE CHECKS")

orphan_queries = {
    "Genes with no relationships": """
        MATCH (n:Gene)
        WHERE NOT (n)--()
        RETURN count(n) AS count
    """,

    "Proteins with no relationships": """
        MATCH (n:Protein)
        WHERE NOT (n)--()
        RETURN count(n) AS count
    """,

    "TumourSamples with no relationships": """
        MATCH (n:TumourSample)
        WHERE NOT (n)--()
        RETURN count(n) AS count
    """,

    "Metrics with no relationships": """
        MATCH (n:Metric)
        WHERE NOT (n)--()
        RETURN count(n) AS count
    """,

    "GOTerms with no relationships": """
        MATCH (n:GOTerm)
        WHERE NOT (n)--()
        RETURN count(n) AS count
    """,

    "Cytokines with no relationships": """
        MATCH (n:Cytokine)
        WHERE NOT (n)--()
        RETURN count(n) AS count
    """,

    "LeukocyteMarkers with no relationships": """
        MATCH (n:LeukocyteMarker)
        WHERE NOT (n)--()
        RETURN count(n) AS count
    """,
}

for name, query in orphan_queries.items():
    count = run(query)[0]["count"]
    print(f"{name:40s} {count}")


# ---------------------------------------------------------
# 13. EXPRESSION MATRIX COMPLETENESS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# EXPRESSION MATRIX COMPLETENESS
# Checks every sample has the expected number of HAS_EXPRESSION edges.
# ------------------------------------------------------------------

heading("EXPRESSION MATRIX COMPLETENESS")

result = run("""
MATCH (s:TumourSample)
OPTIONAL MATCH (s)-[r:HAS_EXPRESSION]->(:Gene)
WITH s, count(r) AS expression_edges
RETURN
    min(expression_edges) AS min_per_sample,
    max(expression_edges) AS max_per_sample,
    avg(expression_edges) AS mean_per_sample
""")[0]

pprint(result)

print("\nExpected each sample to have 18,604 expression edges.")


# ---------------------------------------------------------
# 14. PROTEIN MATRIX COMPLETENESS
# ---------------------------------------------------------

# ------------------------------------------------------------------
# PROTEIN MATRIX COMPLETENESS
# Reports min/max/mean HAS_PROTEIN edges per sample; coverage is expected to vary.
# ------------------------------------------------------------------

heading("HAS_PROTEIN DISTRIBUTION PER SAMPLE")

result = run("""
MATCH (s:TumourSample)
OPTIONAL MATCH (s)-[r:HAS_PROTEIN]->(:Protein)
WITH s, count(r) AS protein_edges
RETURN
    min(protein_edges) AS min_per_sample,
    max(protein_edges) AS max_per_sample,
    avg(protein_edges) AS mean_per_sample
""")[0]

pprint(result)


# ---------------------------------------------------------
# 15. RELATIONSHIP ENDPOINT AUDIT
# ---------------------------------------------------------

# ------------------------------------------------------------------
# RELATIONSHIP ENDPOINT AUDIT
# Lists every (source labels, relationship type, target labels) triple with its count.
# ------------------------------------------------------------------

heading("RELATIONSHIP ENDPOINT TYPES")

endpoint_types = run("""
MATCH (a)-[r]->(b)
RETURN
    labels(a) AS source,
    type(r) AS relationship,
    labels(b) AS target,
    count(*) AS count
ORDER BY relationship, source, target
""")

for row in endpoint_types:
    print(row)


# ---------------------------------------------------------
# 16. FOURTH METRIC — SHOW EVERYTHING CONNECTED TO IT
# ---------------------------------------------------------

# ------------------------------------------------------------------
# METRIC USAGE
# Lists each Metric node's properties and incoming relationship types/counts.
# ------------------------------------------------------------------

heading("METRIC USAGE")

metric_usage = run("""
MATCH (m:Metric)
OPTIONAL MATCH (a)-[r]->(m)
RETURN
    m.name AS metric,
    properties(m) AS metric_properties,
    collect(DISTINCT type(r)) AS incoming_relationship_types,
    count(r) AS incoming_relationship_count
ORDER BY metric
""")

pprint(metric_usage)


# ---------------------------------------------------------
# 17. FINAL SUMMARY
# ---------------------------------------------------------

# ------------------------------------------------------------------
# FINAL SUMMARY
# Prints headline totals against expected values plus a manual checklist.
# ------------------------------------------------------------------

heading("FINAL SUMMARY")

print(f"""
TOTAL NODES:                 {actual_nodes:,}
TOTAL RELATIONSHIPS:         {actual_relationships:,}

Gene CORRELATED_WITH:        {gene_corr:,}
Protein CORRELATED_WITH:     {protein_corr:,}

Expected dissertation values:
Nodes                       21,039
Relationships               631,677
Gene correlations           1,116
Protein correlations        1,564

If all four match, your major graph-count claims are confirmed.

You still need to inspect:
1. the fourth Metric node,
2. any non-zero duplicate-key results,
3. any unexpected orphan nodes,
4. missing required properties,
5. unexpected relationship endpoint patterns.
""")


# ------------------------------------------------------------------
# AD HOC FOLLOW-UP CHECKS
# Extra checks added later to dig into specific questions raised above.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# GO TERM EXAMPLES
# Samples :GOTerm nodes in full to see what a GO-term record looks like.
# ------------------------------------------------------------------

print("\n=== GO TERM EXAMPLES ===")
pprint(run("""
MATCH (g:GOTerm)
RETURN properties(g) AS properties
LIMIT 10
"""))


# ------------------------------------------------------------------
# GO TERM PROPERTY KEYS
# Lists distinct property keys across all :GOTerm nodes to confirm uniformity.
# ------------------------------------------------------------------

print("\n=== GO TERM PROPERTY KEYS ===")
pprint(run("""
MATCH (g:GOTerm)
UNWIND keys(g) AS key
RETURN key, count(*) AS nodes_with_property
ORDER BY key
"""))


# ------------------------------------------------------------------
# GENE SIGNIFICANT PROPERTY VALUES
# Tallies the distinct `significant` values on Gene->Metric edges.
# ------------------------------------------------------------------

print("\n=== GENE SIGNIFICANT PROPERTY VALUES ===")
pprint(run("""
MATCH (:Gene)-[r:CORRELATED_WITH]->(:Metric)
RETURN r.significant AS value, count(*) AS count
ORDER BY count DESC
"""))


# ------------------------------------------------------------------
# PROTEIN SIGNIFICANT PROPERTY VALUES
# Same tally for Protein->Metric edges; expected to come back empty.
# ------------------------------------------------------------------

print("\n=== PROTEIN SIGNIFICANT PROPERTY VALUES ===")
pprint(run("""
MATCH (:Protein)-[r:CORRELATED_WITH]->(:Metric)
RETURN r.significant AS value, count(*) AS count
ORDER BY count DESC
"""))


# ------------------------------------------------------------------
# PROTEIN COVERAGE BY SAMPLE
# Lists per-sample HAS_PROTEIN edge counts to spot low or zero coverage.
# ------------------------------------------------------------------

print("\n=== PROTEIN COVERAGE BY SAMPLE ===")
pprint(run("""
MATCH (t:TumourSample)
OPTIONAL MATCH (t)-[r:HAS_PROTEIN]->(:Protein)
RETURN t.sample_id AS sample_id, count(r) AS protein_edges
ORDER BY protein_edges DESC, sample_id
"""))


# ------------------------------------------------------------------
# CONNECTED METRICS
# Counts each Metric node's total degree as a final connectivity check.
# ------------------------------------------------------------------

print("\n=== CONNECTED METRICS ===")
pprint(run("""
MATCH (m:Metric)
OPTIONAL MATCH (m)-[r]-()
WITH m, count(r) AS degree
RETURN m.name AS metric, degree
ORDER BY metric
"""))


driver.close()