# ------------------------------------------------------------------
# MODULE OVERVIEW
# Single source of truth for the Neo4j graph structure used to ground the LLM.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# GRAPH_SCHEMA DEFINITION
# Plain-text description of node labels, relationships, and domain rules.
# ------------------------------------------------------------------
GRAPH_SCHEMA = """
HGSOC NEO4J KNOWLEDGE GRAPH

==================================================
NODE LABELS
==================================================

TumourSample
Properties:
- sample_id
- stage
- disease_score
- percent_aSMA
- aSMA_intensity
- age
- rcist
- nact
- nact_cycles
- pds_ids
- brca_hrd
- treatment_timing

Gene
Properties:
- name
- hgnc_symbol
- ensembl_id
- gene_type
- is_ecm
- matrisome_division
- matrisome_category

Protein
Properties:
- symbol
- protein_name
- is_ecm
- matrisome_division
- matrisome_category

Metric
Properties:
- name

Valid Metric.name values used by the chatbot:
- sqrt_stiffness_kpa
- stiffness_kpa
- matrix_index

TissueStiffnessMeasurement
Properties:
- id
- value
- sqrt_value
- unit

ClinicalOutcome
Properties:
- id
- event
- response

Survival
Properties:
- id
- os_days

Relapse
Properties:
- id

GOTerm
Properties:
- name

Drug
Properties:
- name

TreatmentStatus
Properties:
- name

Valid TreatmentStatus.name values:
- pre
- post

Cytokine
Properties:
- name

LeukocyteMarker
Properties:
- name
- cell_type
- immune_compartment
- marker_role


==================================================
RELATIONSHIPS
==================================================

(TumourSample)-[:HAS_EXPRESSION {
    expression
}]->(Gene)

(TumourSample)-[:HAS_PROTEIN {
    abundance
}]->(Protein)

(Gene)-[:CORRELATED_WITH {
    pearson_r,
    p_value,
    adj_p_value,
    abs_corr,
    direction,
    significant
}]->(Metric)

(Protein)-[:CORRELATED_WITH {
    pearson_r,
    abs_corr
}]->(Metric)

(Gene)-[:ANNOTATED_WITH]->(GOTerm)

(TumourSample)-[:HAS_STIFFNESS_MEASUREMENT]->
(TissueStiffnessMeasurement)

(TissueStiffnessMeasurement)-[:MEASURES]->
(Metric)

(TumourSample)-[:HAS_CLINICAL_OUTCOME]->
(ClinicalOutcome)

(ClinicalOutcome)-[:INCLUDES]->
(Survival)

(ClinicalOutcome)-[:INCLUDES]->
(Relapse)

(TumourSample)-[:RECEIVED_DRUG]->
(Drug)

(TumourSample)-[:HAS_TREATMENT_STATUS]->
(TreatmentStatus)

(TumourSample)-[:HAS_CYTOKINE {
    abundance
}]->(Cytokine)

(TumourSample)-[:HAS_LEUKOCYTE {
    abundance
}]->(LeukocyteMarker)


==================================================
GRAPH RULES
==================================================

Relationship directions are important.

Use only the relationship directions shown above.

Never invent:
- node labels
- relationship types
- property names
- property values
- graph paths

Relapse:
toString(ClinicalOutcome.event) = "1"

Relapse-free:
toString(ClinicalOutcome.event) = "0"

Gene correlations with tumour stiffness use:
Metric.name = "sqrt_stiffness_kpa"

Protein correlations use:
Metric.name = "matrix_index"

Protein correlations are correlations with the matrix index,
not direct correlations with raw tumour stiffness.

Raw tumour stiffness:
TissueStiffnessMeasurement.value

Tumour stiffness unit:
kPa

Core Matrisome:
matrisome_division = "Core matrisome"

High stiffness:
TissueStiffnessMeasurement.value > 5

Only apply the >5 kPa threshold when the question explicitly
asks about high-stiffness tumours.

Use DISTINCT where duplicate rows may otherwise occur.

Use OPTIONAL MATCH only when information may legitimately
be missing.

Use aggregation functions such as count(), avg(), min(),
max() and collect() only when required by the question.

Missing graph relationships should be interpreted as
unavailable graph data rather than confirmed biological
absence.
"""