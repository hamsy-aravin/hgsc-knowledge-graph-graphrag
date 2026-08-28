# Graph Validation Report

## Objective

The purpose of this document is to verify that the Neo4j knowledge graph was successfully populated and contains the expected entities and relationships.

---

# Validation Queries

## Gene Count

Cypher:

MATCH (g:Gene)
RETURN count(g)

Expected:
18,604

Observed:
18,604

Status:
PASS

---

## Tumour Sample Count

Cypher:

MATCH (s:TumourSample)
RETURN count(s)

Expected:
31

Observed:
31

Status:
PASS

---

## Expression Relationships

Cypher:

MATCH (:TumourSample)-[r:HAS_EXPRESSION]->(:Gene)
RETURN count(r)

Expected:
576,724

Observed:
576,724

Status:
PASS

---

## Clinical Metadata

Cypher:

MATCH (s:TumourSample)
WHERE s.age IS NOT NULL
RETURN count(s)

Observed:
20 samples

Status:
PASS

---

# Data Sources

Transcriptomics:
CANBUILD_Transcriptomics.csv

Mechanical Data:
AllData_CANBUILD_mechanics_simple.csv

Clinical Data:
All_clinical.csv

---

# Summary

The graph was successfully populated with transcriptomic, mechanical and clinical data.

Key statistics:

- Tumour Samples: 31
- Genes: 18,604
- Expression Relationships: 576,724
- Clinical Samples Matched: 20

