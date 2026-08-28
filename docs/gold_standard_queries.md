# Gold Standard Query Set

## Purpose

This document contains manually written Cypher queries for biological benchmark questions.

These queries serve as the ground-truth reference against which LLM-generated Cypher will be evaluated.

---

# Q1

Question:

Which genes are most strongly correlated with tumour stiffness?

Cypher:

```cypher
MATCH (g:Gene)-[r:CORRELATED_WITH]->(m:Metric)
WHERE m.name CONTAINS "stiffness"
RETURN g.name, r.correlation
ORDER BY ABS(r.correlation) DESC
LIMIT 20
```

---

# Q2

Question:

Which tumour samples experienced relapse?

Cypher:

```cypher
MATCH (s:TumourSample)-[:HAS_CLINICAL_OUTCOME]->(o:ClinicalOutcome)
WHERE o.name = "Relapse"
RETURN s.sample_id
```

---

# Q3

Question:

Which GO terms are associated with stiffness-related genes?

Cypher:

```cypher
MATCH (g:Gene)-[:CORRELATED_WITH]->(m:Metric)
MATCH (g)-[:ANNOTATED_WITH]->(go:GOTerm)
WHERE m.name CONTAINS "stiffness"
RETURN DISTINCT go.name
```

---

# Q4

Question:

Which drugs were administered to relapse samples?

Cypher:

```cypher
MATCH (s:TumourSample)-[:HAS_CLINICAL_OUTCOME]->(:ClinicalOutcome {name:"Relapse"})
MATCH (s)-[:RECEIVED_DRUG]->(d:Drug)
RETURN DISTINCT d.name
```

---

# Q5

Question:

Which cytokines are associated with high stiffness?

Cypher:

```cypher
MATCH (s:TumourSample)-[:HAS_METRIC]->(m:Metric)
MATCH (s)-[:HAS_CYTOKINE]->(c:Cytokine)
WHERE m.name = "stiffness"
RETURN c.name
```

---

Additional benchmark questions will be added as the graph evolves.