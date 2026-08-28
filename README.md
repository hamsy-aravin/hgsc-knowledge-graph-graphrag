# HGSC Knowledge Graph & GraphRAG Framework

## Constructing a Knowledge Graph and GraphRAG Framework for Investigating the Tumour Microenvironment of High-Grade Serous Ovarian Cancer

**MSc Bioinformatics Research Project**  
**Queen Mary University of London**  
**2026**

**Author:** Hamsathvani Aravinthan  
**Supervisor:** Dr Eleni Maniati

---

## Overview

High-grade serous ovarian carcinoma (HGSC) is the most lethal gynaecological malignancy in high-income countries and is characterised by extensive interactions between malignant cells and the surrounding tumour microenvironment (TME).

The tumour microenvironment includes:

- the extracellular matrix (ECM);
- stromal cells;
- immune-cell populations;
- cytokine signalling;
- tissue mechanics;
- molecular expression profiles;
- and clinical characteristics.

These measurements are commonly generated and analysed separately. Even when multi-modal integration is performed, information can be reduced into fixed summary outputs, potentially limiting the ability to interrogate the individual biological measurements and statistical associations that produced those summaries.

This project investigates whether a **knowledge graph** can provide an alternative representation for heterogeneous HGSC tumour-microenvironment data while retaining the underlying statistical evidence as directly queryable relationships.

The project combines:

- multi-modal data cleaning and harmonisation;
- transcriptomic analysis;
- principal component analysis;
- gene–stiffness correlation analysis;
- protein–matrix-index correlation analysis;
- Gene Ontology enrichment;
- Neo4j knowledge-graph construction;
- graph integrity validation;
- natural-language-to-Cypher generation;
- GraphRAG;
- the OpenAI Responses API;
- Streamlit;
- and systematic chatbot benchmarking.

The resulting system allows users to ask natural-language questions about the CANBUILD HGSC cohort. Questions are translated into schema-grounded Cypher queries, executed against Neo4j, and converted into natural-language answers grounded in the returned graph data.

---

# Research Question

> Can a knowledge graph built from one cohort's primary statistics, exposed through a schema-grounded GraphRAG chatbot, make a fragmented tumour microenvironment dataset queryable in natural language without sacrificing the traceability of the underlying measurements?

---

# Project Aims

The project was structured around three principal aims.

## Aim 1 — Construct a Multimodal Knowledge Graph

Construct a Neo4j knowledge graph integrating:

- transcriptomic data;
- matrisome proteomic data;
- cytokine measurements;
- leukocyte measurements;
- biomechanical measurements;
- clinical outcomes;
- treatment information;
- and functional annotations.

Statistical associations are represented as graph relationships containing the corresponding quantitative evidence.

## Aim 2 — Develop a GraphRAG Chatbot

Develop a natural-language interface capable of:

1. receiving a biological question;
2. translating the question into schema-grounded Cypher;
3. validating the generated Cypher;
4. executing the query against Neo4j in read-only mode;
5. retrieving the corresponding graph evidence;
6. generating a natural-language answer from those retrieved rows;
7. exposing both the generated Cypher and retrieved data to the user.

## Aim 3 — Evaluate GraphRAG Reliability

Evaluate the system across a structured benchmark assessing:

- query execution;
- schema correctness;
- row-count agreement;
- logical equivalence;
- result equivalence;
- overall query correctness;
- answer grounding;
- and, where assessable, scientific accuracy.

---

# Dataset

The project uses data from the **CANBUILD HGSC cohort**, originally described by Pearce et al. (2018).

Omental metastatic tumour tissue was characterised across complementary biological layers including:

- tissue architecture;
- cellularity;
- tissue biomechanics;
- transcriptomics;
- matrisome proteomics;
- cytokine and chemokine measurements;
- and clinical information.

The data were supplied as separate modality-specific files rather than as a single integrated table.

Clinical records covered **51 patients**, while molecular and biomechanical datasets covered partially overlapping subsets of the cohort.

Key analysis-specific sample sizes were:

| Analysis | Sample Size |
|---|---:|
| Clinical dataset | 51 |
| Transcriptomic–stiffness analysis | 31 |
| Proteomic–matrix-index analysis | 29 |
| Graph-linked TumourSample nodes | 31 |

The project also retained the previously published **matrix index**, a composite matrisome-related phenotype derived in the original CANBUILD study.

---

# Project Workflow

```text
CANBUILD multimodal datasets
            │
            ▼
Data cleaning and harmonisation
            │
            ▼
Cross-modality sample matching
            │
            ▼
Statistical and bioinformatic analysis
   ├── PCA
   ├── Gene–stiffness correlation
   ├── Protein–matrix-index correlation
   └── GO enrichment
            │
            ▼
Knowledge Graph Construction
            │
            ▼
Neo4j Graph Validation
            │
            ▼
GraphRAG Pipeline
   ├── Natural-language question
   ├── LLM Cypher generation
   ├── Query validation
   ├── Neo4j execution
   ├── Evidence retrieval
   └── LLM answer generation
            │
            ▼
Streamlit Application
            │
            ▼
25-question benchmark evaluation
