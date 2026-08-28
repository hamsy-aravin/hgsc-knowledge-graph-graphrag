"""
Manually validated Cypher benchmark for the HGSOC
knowledge graph.

These queries form the human-authored gold-standard
reference against which model-generated Cypher and retrieved
outputs are evaluated.

The queries must not be generated or modified automatically
during chatbot benchmark execution.
"""

# ------------------------------------------------------------------
# GOLD-STANDARD CYPHER
# Human-authored ground-truth queries the chatbot's Cypher is judged against.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# GOLD-STANDARD QUERIES
# The 25 hand-written Cypher queries (Q1-Q25), one per benchmark question.
# ------------------------------------------------------------------

MANUAL_QUERIES = {
    # -----------------------------------------------------
    # Category A — Tumour Mechanics
    # -----------------------------------------------------

    "Q1": """
        MATCH (g:Gene)-[r:CORRELATED_WITH]->
              (:Metric {name: "sqrt_stiffness_kpa"})
        WHERE r.pearson_r IS NOT NULL
        RETURN
            g.name AS Gene,
            r.pearson_r AS Correlation,
            r.p_value AS P_Value
        ORDER BY Correlation DESC
        LIMIT 20
    """,

    "Q2": """
        MATCH (g:Gene)-[r:CORRELATED_WITH]->
              (:Metric {name: "sqrt_stiffness_kpa"})
        WHERE r.pearson_r IS NOT NULL
        RETURN
            g.name AS Gene,
            r.pearson_r AS Correlation,
            r.p_value AS P_Value
        ORDER BY Correlation ASC
        LIMIT 20
    """,

    "Q3": """
        MATCH (p:Protein)-[r:CORRELATED_WITH]->
              (:Metric {name: "matrix_index"})
        WHERE r.pearson_r IS NOT NULL
        RETURN
            p.symbol AS Protein,
            p.protein_name AS Protein_Name,
            p.matrisome_division AS Matrisome_Division,
            p.matrisome_category AS Matrisome_Category,
            r.pearson_r AS Correlation,
            r.p_value AS P_Value
        ORDER BY Correlation DESC
        LIMIT 20
    """,

    "Q4": """
        MATCH (p:Protein)-[r:CORRELATED_WITH]->
              (:Metric {name: "matrix_index"})
        WHERE r.pearson_r IS NOT NULL
        RETURN
            p.symbol AS Protein,
            p.protein_name AS Protein_Name,
            p.matrisome_division AS Matrisome_Division,
            p.matrisome_category AS Matrisome_Category,
            r.pearson_r AS Correlation,
            r.p_value AS P_Value
        ORDER BY Correlation ASC
        LIMIT 20
    """,

    "Q5": """
        MATCH (s:TumourSample)
              -[:HAS_STIFFNESS_MEASUREMENT]->
              (t:TissueStiffnessMeasurement)
        WHERE t.value IS NOT NULL
        RETURN
            s.sample_id AS Sample,
            t.value AS Stiffness_kPa
        ORDER BY Stiffness_kPa DESC
    """,

    # -----------------------------------------------------
    # Category B — Clinical Outcomes
    # -----------------------------------------------------

    "Q6": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        WHERE toString(o.event) = "1"
        RETURN
            s.sample_id AS Sample
        ORDER BY Sample
    """,

    "Q7": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        WHERE toString(o.event) = "0"
        RETURN
            s.sample_id AS Sample
        ORDER BY Sample
    """,

    "Q8": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (:ClinicalOutcome)
              -[:INCLUDES]->
              (sv:Survival)
        WHERE sv.os_days IS NOT NULL
        RETURN
            s.sample_id AS Sample,
            sv.os_days AS Overall_Survival_Days
        ORDER BY Overall_Survival_Days DESC
    """,

    "Q9": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (:ClinicalOutcome)
              -[:INCLUDES]->
              (sv:Survival)
        WHERE sv.os_days IS NOT NULL
        RETURN
            s.sample_id AS Sample,
            sv.os_days AS Overall_Survival_Days
        ORDER BY Overall_Survival_Days ASC
    """,

    "Q10": """
        MATCH (s:TumourSample)
              -[:HAS_STIFFNESS_MEASUREMENT]->
              (t:TissueStiffnessMeasurement)
        MATCH (s)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        WHERE t.value IS NOT NULL
        RETURN
            CASE toString(o.event)
                WHEN "1" THEN "Relapse"
                WHEN "0" THEN "Relapse-free"
                ELSE "Unknown"
            END AS Relapse_Status,
            count(s) AS Number_of_Samples,
            avg(t.value) AS Mean_Stiffness_kPa,
            min(t.value) AS Minimum_Stiffness_kPa,
            max(t.value) AS Maximum_Stiffness_kPa
        ORDER BY Relapse_Status
    """,

    # -----------------------------------------------------
    # Category C — Functional Biology
    # -----------------------------------------------------

    "Q11": """
        MATCH (g:Gene)-[r:CORRELATED_WITH]->
              (:Metric {name: "sqrt_stiffness_kpa"})
        WHERE r.pearson_r IS NOT NULL

        WITH
            g,
            abs(r.pearson_r) AS Absolute_Correlation
        ORDER BY Absolute_Correlation DESC
        LIMIT 100

        MATCH (g)-[:ANNOTATED_WITH]->(go:GOTerm)

        RETURN
            go.name AS GO_Term,
            count(DISTINCT g)
                AS Number_of_Strongly_Correlated_Genes,
            avg(Absolute_Correlation)
                AS Mean_Absolute_Correlation
        ORDER BY
            Number_of_Strongly_Correlated_Genes DESC,
            Mean_Absolute_Correlation DESC
        LIMIT 20
    """,

    "Q12": """
        MATCH (g:Gene)-[r:CORRELATED_WITH]->
              (:Metric {name: "sqrt_stiffness_kpa"})
        WHERE g.is_ecm = true
          AND r.pearson_r IS NOT NULL
        RETURN
            g.name AS Gene,
            g.matrisome_division AS Matrisome_Division,
            g.matrisome_category AS Matrisome_Category,
            r.pearson_r AS Correlation,
            abs(r.pearson_r) AS Absolute_Correlation,
            r.p_value AS P_Value
        ORDER BY Absolute_Correlation DESC
        LIMIT 20
    """,

    "Q13": """
        MATCH (g:Gene)-[r:CORRELATED_WITH]->
              (:Metric {name: "sqrt_stiffness_kpa"})
        WHERE g.is_ecm = true
          AND r.pearson_r IS NOT NULL
          AND abs(r.pearson_r) >= 0.6
        RETURN
            g.matrisome_division AS Matrisome_Division,
            g.matrisome_category AS Matrisome_Category,
            count(DISTINCT g) AS Number_of_Genes,
            avg(r.pearson_r) AS Mean_Correlation,
            avg(abs(r.pearson_r))
                AS Mean_Absolute_Correlation
        ORDER BY
            Number_of_Genes DESC,
            Mean_Absolute_Correlation DESC
    """,

    "Q14": """
        MATCH (p:Protein)-[r:CORRELATED_WITH]->
              (:Metric {name: "matrix_index"})
        WHERE p.is_ecm = true
          AND r.pearson_r IS NOT NULL
        RETURN
            p.symbol AS Protein,
            p.protein_name AS Protein_Name,
            p.matrisome_division AS Matrisome_Division,
            p.matrisome_category AS Matrisome_Category,
            r.pearson_r AS Correlation,
            abs(r.pearson_r) AS Absolute_Correlation,
            r.p_value AS P_Value
        ORDER BY Absolute_Correlation DESC
        LIMIT 20
    """,

    "Q15": """
        MATCH (g:Gene)-[r:CORRELATED_WITH]->
              (:Metric {name: "sqrt_stiffness_kpa"})
        WHERE g.matrisome_division = "Core matrisome"
          AND r.pearson_r IS NOT NULL
        RETURN
            g.name AS Gene,
            g.matrisome_division AS Matrisome_Division,
            g.matrisome_category AS Matrisome_Category,
            r.pearson_r AS Correlation,
            abs(r.pearson_r) AS Absolute_Correlation,
            r.p_value AS P_Value
        ORDER BY Absolute_Correlation DESC
        LIMIT 20
    """,

    # -----------------------------------------------------
    # Category D — Treatment
    # -----------------------------------------------------

    "Q16": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        MATCH (s)-[:RECEIVED_DRUG]->(d:Drug)
        WHERE toString(o.event) = "1"
        RETURN
            d.name AS Drug,
            count(DISTINCT s)
                AS Number_of_Relapse_Samples,
            collect(DISTINCT s.sample_id) AS Samples
        ORDER BY
            Number_of_Relapse_Samples DESC,
            Drug
    """,

    "Q17": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        MATCH (s)-[:RECEIVED_DRUG]->(d:Drug)
        WHERE toString(o.event) = "0"
        RETURN
            d.name AS Drug,
            count(DISTINCT s)
                AS Number_of_Relapse_Free_Samples,
            collect(DISTINCT s.sample_id) AS Samples
        ORDER BY
            Number_of_Relapse_Free_Samples DESC,
            Drug
    """,

    "Q18": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        MATCH (s)
              -[:HAS_TREATMENT_STATUS]->
              (t:TreatmentStatus)
        WHERE toString(o.event) = "1"
        RETURN
            t.name AS Treatment_Status,
            count(DISTINCT s)
                AS Number_of_Relapse_Samples,
            collect(DISTINCT s.sample_id) AS Samples
        ORDER BY Number_of_Relapse_Samples DESC
    """,

    "Q19": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        WHERE toString(o.event) = "1"
          AND s.nact_cycles IS NOT NULL
        RETURN
            s.sample_id AS Sample,
            s.nact_cycles AS NACT_Cycles
        ORDER BY
            NACT_Cycles DESC,
            Sample
    """,

    "Q20": """
        MATCH (s:TumourSample)
              -[:RECEIVED_DRUG]->
              (d:Drug)
        MATCH (s)
              -[:HAS_STIFFNESS_MEASUREMENT]->
              (t:TissueStiffnessMeasurement)
        WHERE t.value IS NOT NULL
        RETURN
            d.name AS Drug,
            count(DISTINCT s) AS Number_of_Samples,
            avg(t.value) AS Mean_Stiffness_kPa,
            min(t.value) AS Minimum_Stiffness_kPa,
            max(t.value) AS Maximum_Stiffness_kPa,
            collect(DISTINCT s.sample_id) AS Samples
        ORDER BY Mean_Stiffness_kPa DESC
    """,

    # -----------------------------------------------------
    # Category E — Immune Microenvironment
    # -----------------------------------------------------

    "Q21": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        MATCH (s)-[r:HAS_CYTOKINE]->(c:Cytokine)
        WHERE toString(o.event) = "1"
          AND r.abundance IS NOT NULL
        RETURN
            c.name AS Cytokine,
            count(DISTINCT s) AS Number_of_Samples,
            avg(r.abundance) AS Mean_Abundance,
            min(r.abundance) AS Minimum_Abundance,
            max(r.abundance) AS Maximum_Abundance
        ORDER BY Mean_Abundance DESC
        LIMIT 20
    """,

    "Q22": """
        MATCH (s:TumourSample)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        MATCH (s)
              -[r:HAS_LEUKOCYTE]->
              (l:LeukocyteMarker)
        WHERE toString(o.event) = "1"
          AND r.abundance IS NOT NULL
        RETURN
            l.name AS Leukocyte_Marker,
            l.cell_type AS Cell_Type,
            l.immune_compartment AS Immune_Compartment,
            count(DISTINCT s) AS Number_of_Samples,
            avg(r.abundance) AS Mean_Abundance,
            min(r.abundance) AS Minimum_Abundance,
            max(r.abundance) AS Maximum_Abundance
        ORDER BY Mean_Abundance DESC
    """,

    "Q23": """
        MATCH (s:TumourSample)
              -[:HAS_STIFFNESS_MEASUREMENT]->
              (t:TissueStiffnessMeasurement)
        MATCH (s)-[r:HAS_CYTOKINE]->(c:Cytokine)
        WHERE t.value > 5
          AND r.abundance IS NOT NULL
        RETURN
            c.name AS Cytokine,
            count(DISTINCT s)
                AS Number_of_High_Stiffness_Samples,
            avg(r.abundance) AS Mean_Abundance,
            collect(DISTINCT s.sample_id) AS Samples
        ORDER BY Mean_Abundance DESC
        LIMIT 20
    """,

    "Q24": """
        MATCH (s:TumourSample)
              -[:HAS_STIFFNESS_MEASUREMENT]->
              (t:TissueStiffnessMeasurement)
        MATCH (s)
              -[r:HAS_LEUKOCYTE]->
              (l:LeukocyteMarker)
        WHERE t.value > 5
          AND r.abundance IS NOT NULL
        RETURN
            l.name AS Leukocyte_Marker,
            l.cell_type AS Cell_Type,
            l.immune_compartment AS Immune_Compartment,
            count(DISTINCT s)
                AS Number_of_High_Stiffness_Samples,
            avg(r.abundance) AS Mean_Abundance,
            collect(DISTINCT s.sample_id) AS Samples
        ORDER BY Mean_Abundance DESC
    """,

    "Q25": """
        MATCH ()-[all_r:HAS_CYTOKINE]->(c:Cytokine)
        WHERE all_r.abundance IS NOT NULL

        WITH
            c,
            avg(all_r.abundance)
                AS Cohort_Mean_Abundance

        MATCH (s:TumourSample)
              -[:HAS_STIFFNESS_MEASUREMENT]->
              (t:TissueStiffnessMeasurement)
        MATCH (s)
              -[:HAS_CLINICAL_OUTCOME]->
              (o:ClinicalOutcome)
        MATCH (s)-[r:HAS_CYTOKINE]->(c)

        WHERE t.value > 5
          AND toString(o.event) = "1"
          AND r.abundance > Cohort_Mean_Abundance

        RETURN
            s.sample_id AS Sample,
            t.value AS Stiffness_kPa,
            c.name AS Cytokine,
            r.abundance AS Sample_Abundance,
            Cohort_Mean_Abundance,
            r.abundance - Cohort_Mean_Abundance
                AS Abundance_Above_Mean
        ORDER BY
            Stiffness_kPa DESC,
            Abundance_Above_Mean DESC
    """,
}


# ------------------------------------------------------------------
# EXPECTED ROW COUNTS
# Known-correct row count each manual query should return against the live graph.
# ------------------------------------------------------------------

EXPECTED_MANUAL_ROW_COUNTS = {
    "Q1": 20,
    "Q2": 20,
    "Q3": 20,
    "Q4": 20,
    "Q5": 31,
    "Q6": 13,
    "Q7": 18,
    "Q8": 25,
    "Q9": 25,
    "Q10": 2,
    "Q11": 20,
    "Q12": 20,
    "Q13": 6,
    "Q14": 20,
    "Q15": 20,
    "Q16": 3,
    "Q17": 2,
    "Q18": 2,
    "Q19": 8,
    "Q20": 3,
    "Q21": 20,
    "Q22": 5,
    "Q23": 20,
    "Q24": 4,
    "Q25": 46,
}


# ------------------------------------------------------------------
# MANUAL QUERY VALIDATION
# Checks completeness, keying, RETURN clauses, and absence of write keywords.
# ------------------------------------------------------------------

def validate_manual_queries() -> None:
    """
    Confirm that exactly 25 complete manual Cypher queries
    are present and correspond to the 25 benchmark IDs.
    """

    expected_question_ids = {
        f"Q{number}"
        for number in range(1, 26)
    }

    actual_query_ids = set(
        MANUAL_QUERIES
    )

    if actual_query_ids != expected_question_ids:
        missing_ids = sorted(
            expected_question_ids
            - actual_query_ids
        )

        unexpected_ids = sorted(
            actual_query_ids
            - expected_question_ids
        )

        error_parts = []

        if missing_ids:
            error_parts.append(
                "Missing query IDs: "
                + ", ".join(missing_ids)
            )

        if unexpected_ids:
            error_parts.append(
                "Unexpected query IDs: "
                + ", ".join(unexpected_ids)
            )

        raise ValueError(
            "Invalid manual-query IDs. "
            + " | ".join(error_parts)
        )

    invalid_queries = [
        question_id
        for question_id, query
        in MANUAL_QUERIES.items()
        if (
            not isinstance(query, str)
            or not query.strip()
        )
    ]

    if invalid_queries:
        raise ValueError(
            "Empty or invalid manual queries: "
            + ", ".join(invalid_queries)
        )

    missing_return_clauses = [
        question_id
        for question_id, query
        in MANUAL_QUERIES.items()
        if "RETURN" not in query.upper()
    ]

    if missing_return_clauses:
        raise ValueError(
            "Manual queries without RETURN clauses: "
            + ", ".join(missing_return_clauses)
        )

    forbidden_terms = [
        "CREATE",
        "MERGE",
        "DELETE",
        "DETACH DELETE",
        "SET",
        "REMOVE",
        "DROP",
        "LOAD CSV",
        "CALL",
    ]

    unsafe_queries = []

    for question_id, query in (
        MANUAL_QUERIES.items()
    ):
        upper_query = query.upper()

        matched_terms = [
            term
            for term in forbidden_terms
            if term in upper_query
        ]

        if matched_terms:
            unsafe_queries.append(
                (
                    question_id,
                    matched_terms,
                )
            )

    if unsafe_queries:
        details = "; ".join(
            f"{question_id}: {', '.join(terms)}"
            for question_id, terms
            in unsafe_queries
        )

        raise ValueError(
            "Potential write operations detected: "
            + details
        )

    expected_count_ids = set(
        EXPECTED_MANUAL_ROW_COUNTS
    )

    if expected_count_ids != expected_question_ids:
        raise ValueError(
            "EXPECTED_MANUAL_ROW_COUNTS must contain "
            "one entry for each question."
        )


# ------------------------------------------------------------------
# QUERY LOOKUP HELPER
# Returns one whitespace-trimmed manual query by question ID.
# ------------------------------------------------------------------

def get_clean_manual_query(
    question_id: str
) -> str:
    """
    Return one manually validated query with leading and
    trailing whitespace removed.
    """

    normalised_id = question_id.strip().upper()

    if normalised_id not in MANUAL_QUERIES:
        raise KeyError(
            f"Unknown benchmark question ID: "
            f"{normalised_id}"
        )

    return MANUAL_QUERIES[
        normalised_id
    ].strip()


# ------------------------------------------------------------------
# CLI SELF-TEST
# Validates the manual query set and prints each question's expected row count.
# ------------------------------------------------------------------

if __name__ == "__main__":
    validate_manual_queries()

    print(
        "Manual-query validation passed."
    )

    print(
        f"Number of manual queries: "
        f"{len(MANUAL_QUERIES)}"
    )

    for question_id in MANUAL_QUERIES:
        expected_rows = (
            EXPECTED_MANUAL_ROW_COUNTS[
                question_id
            ]
        )

        print(
            f"{question_id}: "
            f"expected {expected_rows} rows"
        )