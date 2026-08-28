# HGSOC Knowledge Graph Schema

## Overview

This knowledge graph integrates transcriptomic, mechanical and clinical datasets from patients with High Grade Serous Ovarian Carcinoma (HGSOC).

The graph is designed to support biological exploration and GraphRAG-based querying.

---

# Node Types

## TumourSample

Represents an individual patient tumour sample.

Properties:
- sample_id
- disease_score
- age
- rcist
- brca_hrd
- percent_aSMA
- aSMA_intensity
- nact
- nact_cycles
- pds_ids

---

## Gene

Represents a gene measured in transcriptomic analysis.

Properties:
- name
- hgnc_symbol
- ensembl_id
- gene_type

---

## Protein

Represents a protein associated with a gene.

Properties:
- name

---

## Metric

Represents a biological or mechanical measurement.

Properties:
- name
- value

Examples:
- stiffness
- relaxation_percent

---

## ClinicalOutcome

Represents patient outcome.

Properties:
- name

Examples:
- Relapse
- Survival

---

## GOTerm

Represents a Gene Ontology annotation.

Properties:
- name
- category

---

## Drug

Represents administered treatment.

Properties:
- name

---

## Cytokine

Represents immune signalling molecules.

Properties:
- name

---

## Leukocyte

Represents immune cell populations.

Properties:
- name

---

# Relationships

(TumourSample)-[:HAS_EXPRESSION]->(Gene)

(TumourSample)-[:HAS_METRIC]->(Metric)

(TumourSample)-[:HAS_CLINICAL_OUTCOME]->(ClinicalOutcome)

(TumourSample)-[:RECEIVED_DRUG]->(Drug)

(TumourSample)-[:HAS_CYTOKINE]->(Cytokine)

(TumourSample)-[:HAS_LEUKOCYTE]->(Leukocyte)

(Gene)-[:CORRELATED_WITH]->(Metric)

(Protein)-[:CORRELATED_WITH]->(Metric)

(Gene)-[:ANNOTATED_WITH]->(GOTerm)

(TumourSample)-[:HAS_STAGE]->(Stage)

(TumourSample)-[:HAS_TREATMENT_STATUS]->(TreatmentStatus)