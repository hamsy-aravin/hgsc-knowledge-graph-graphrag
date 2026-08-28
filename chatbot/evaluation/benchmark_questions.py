"""
Fixed biological-question benchmark for evaluating the
HGSOC knowledge-graph chatbot.

The benchmark contains 25 questions across five domains:

A. Tumour mechanics
B. Clinical outcomes
C. Functional biology
D. Treatment
E. Immune microenvironment

The wording should remain unchanged between benchmark runs
to ensure that evaluation results are comparable.
"""

# ------------------------------------------------------------------
# BENCHMARK INPUT DATA
# Fixed question text, category groupings, and per-question objectives.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# CATEGORY DEFINITIONS
# Maps each of the five biological domains (A-E) to its name and question IDs.
# ------------------------------------------------------------------

BENCHMARK_CATEGORIES = {
    "A": {
        "name": "Tumour Mechanics",
        "question_ids": ["Q1", "Q2", "Q3", "Q4", "Q5"],
    },
    "B": {
        "name": "Clinical Outcomes",
        "question_ids": ["Q6", "Q7", "Q8", "Q9", "Q10"],
    },
    "C": {
        "name": "Functional Biology",
        "question_ids": ["Q11", "Q12", "Q13", "Q14", "Q15"],
    },
    "D": {
        "name": "Treatment",
        "question_ids": ["Q16", "Q17", "Q18", "Q19", "Q20"],
    },
    "E": {
        "name": "Immune Microenvironment",
        "question_ids": ["Q21", "Q22", "Q23", "Q24", "Q25"],
    },
}


# ------------------------------------------------------------------
# BENCHMARK QUESTIONS
# The 25 fixed question strings (Q1-Q25); wording is frozen once written.
# ------------------------------------------------------------------

BENCHMARK_QUESTIONS = {
    # -----------------------------------------------------
    # Category A — Tumour Mechanics
    # -----------------------------------------------------

    "Q1": (
        "Which genes are most positively correlated "
        "with tumour stiffness?"
    ),

    "Q2": (
        "Which genes are most negatively correlated "
        "with tumour stiffness?"
    ),

    "Q3": (
        "Which proteins are most positively correlated "
        "with the matrix index?"
    ),

    "Q4": (
        "Which proteins are most negatively correlated "
        "with the matrix index?"
    ),

    "Q5": (
        "Which tumour samples exhibit the highest "
        "stiffness values?"
    ),

    # -----------------------------------------------------
    # Category B — Clinical Outcomes
    # -----------------------------------------------------

    "Q6": (
        "Which tumour samples relapsed?"
    ),

    "Q7": (
        "Which tumour samples remained relapse-free?"
    ),

    "Q8": (
        "Which tumour samples exhibited the longest "
        "survival?"
    ),

    "Q9": (
        "Which tumour samples exhibited the shortest "
        "survival?"
    ),

    "Q10": (
        "How does tumour stiffness differ between relapse "
        "and relapse-free samples?"
    ),

    # -----------------------------------------------------
    # Category C — Functional Biology
    # -----------------------------------------------------

    "Q11": (
        "Which GO terms are associated with the strongest "
        "stiffness-related genes?"
    ),

    "Q12": (
        "Which extracellular matrix (ECM) genes correlate "
        "most strongly with stiffness?"
    ),

    "Q13": (
        "Which matrisome divisions and categories are most "
        "represented amongst stiffness-associated genes?"
    ),

    "Q14": (
        "Which ECM proteins correlate most strongly with "
        "the matrix index?"
    ),

    "Q15": (
        "Which stiffness-associated genes belong to the "
        "Core Matrisome?"
    ),

    # -----------------------------------------------------
    # Category D — Treatment
    # -----------------------------------------------------

    "Q16": (
        "Which drugs were administered to relapse patients?"
    ),

    "Q17": (
        "Which drugs were administered to non-relapse "
        "patients?"
    ),

    "Q18": (
        "Which treatment statuses occur in relapse samples?"
    ),

    "Q19": (
        "How many neoadjuvant chemotherapy (NACT) cycles "
        "were received by relapsed patients?"
    ),

    "Q20": (
        "Do tumour samples associated with different drug "
        "regimens exhibit differences in tumour stiffness?"
    ),

    # -----------------------------------------------------
    # Category E — Immune Microenvironment
    # -----------------------------------------------------

    "Q21": (
        "Which cytokines are most abundant in relapse "
        "tumours?"
    ),

    "Q22": (
        "Which leukocyte markers are most abundant in "
        "relapse tumours?"
    ),

    "Q23": (
        "Which cytokines are most abundant in "
        "high-stiffness tumours?"
    ),

    "Q24": (
        "Which leukocyte markers are most abundant in "
        "high-stiffness tumours?"
    ),

    "Q25": (
        "Which tumour samples simultaneously exhibit high "
        "stiffness, relapse, and elevated cytokine "
        "abundance?"
    ),
}


# ------------------------------------------------------------------
# QUESTION METADATA
# Per-question category, domain, and plain-English objective.
# ------------------------------------------------------------------

QUESTION_METADATA = {
    "Q1": {
        "category": "A",
        "domain": "Tumour Mechanics",
        "objective": (
            "Identify genes showing the strongest positive "
            "associations with square-root-transformed "
            "tumour stiffness."
        ),
    },

    "Q2": {
        "category": "A",
        "domain": "Tumour Mechanics",
        "objective": (
            "Identify genes showing the strongest inverse "
            "associations with square-root-transformed "
            "tumour stiffness."
        ),
    },

    "Q3": {
        "category": "A",
        "domain": "Tumour Mechanics",
        "objective": (
            "Identify proteins showing the strongest "
            "positive associations with the matrix index."
        ),
    },

    "Q4": {
        "category": "A",
        "domain": "Tumour Mechanics",
        "objective": (
            "Identify proteins showing the strongest "
            "inverse associations with the matrix index."
        ),
    },

    "Q5": {
        "category": "A",
        "domain": "Tumour Mechanics",
        "objective": (
            "Rank tumour samples by measured tissue "
            "stiffness."
        ),
    },

    "Q6": {
        "category": "B",
        "domain": "Clinical Outcomes",
        "objective": (
            "Identify tumour samples associated with a "
            "recorded relapse event."
        ),
    },

    "Q7": {
        "category": "B",
        "domain": "Clinical Outcomes",
        "objective": (
            "Identify tumour samples without a recorded "
            "relapse event."
        ),
    },

    "Q8": {
        "category": "B",
        "domain": "Clinical Outcomes",
        "objective": (
            "Rank tumour samples by longest recorded "
            "overall survival."
        ),
    },

    "Q9": {
        "category": "B",
        "domain": "Clinical Outcomes",
        "objective": (
            "Rank tumour samples by shortest recorded "
            "overall survival."
        ),
    },

    "Q10": {
        "category": "B",
        "domain": "Clinical Outcomes",
        "objective": (
            "Compare tumour stiffness descriptively between "
            "relapse and relapse-free groups."
        ),
    },

    "Q11": {
        "category": "C",
        "domain": "Functional Biology",
        "objective": (
            "Identify GO terms linked to genes with the "
            "strongest absolute stiffness correlations."
        ),
    },

    "Q12": {
        "category": "C",
        "domain": "Functional Biology",
        "objective": (
            "Identify ECM-classified genes with the "
            "strongest absolute correlations with tumour "
            "stiffness."
        ),
    },

    "Q13": {
        "category": "C",
        "domain": "Functional Biology",
        "objective": (
            "Summarise matrisome divisions and categories "
            "amongst ECM genes with absolute stiffness "
            "correlations of at least 0.6."
        ),
    },

    "Q14": {
        "category": "C",
        "domain": "Functional Biology",
        "objective": (
            "Identify ECM-classified proteins with the "
            "strongest absolute correlations with the "
            "matrix index."
        ),
    },

    "Q15": {
        "category": "C",
        "domain": "Functional Biology",
        "objective": (
            "Identify Core Matrisome genes with the "
            "strongest absolute correlations with tumour "
            "stiffness."
        ),
    },

    "Q16": {
        "category": "D",
        "domain": "Treatment",
        "objective": (
            "Identify drugs recorded for tumour samples "
            "associated with relapse."
        ),
    },

    "Q17": {
        "category": "D",
        "domain": "Treatment",
        "objective": (
            "Identify drugs recorded for relapse-free "
            "tumour samples."
        ),
    },

    "Q18": {
        "category": "D",
        "domain": "Treatment",
        "objective": (
            "Determine treatment-status categories "
            "represented amongst relapse samples."
        ),
    },

    "Q19": {
        "category": "D",
        "domain": "Treatment",
        "objective": (
            "Retrieve NACT-cycle counts recorded for "
            "samples associated with relapse."
        ),
    },

    "Q20": {
        "category": "D",
        "domain": "Treatment",
        "objective": (
            "Summarise tumour stiffness across recorded "
            "drug-treatment groups."
        ),
    },

    "Q21": {
        "category": "E",
        "domain": "Immune Microenvironment",
        "objective": (
            "Calculate mean cytokine abundance across "
            "relapse-associated tumour samples."
        ),
    },

    "Q22": {
        "category": "E",
        "domain": "Immune Microenvironment",
        "objective": (
            "Calculate mean leukocyte-marker abundance "
            "across relapse-associated tumour samples."
        ),
    },

    "Q23": {
        "category": "E",
        "domain": "Immune Microenvironment",
        "objective": (
            "Identify the most abundant cytokines amongst "
            "tumours with stiffness above 5 kPa."
        ),
    },

    "Q24": {
        "category": "E",
        "domain": "Immune Microenvironment",
        "objective": (
            "Identify the most abundant leukocyte markers "
            "amongst tumours with stiffness above 5 kPa."
        ),
    },

    "Q25": {
        "category": "E",
        "domain": "Immune Microenvironment",
        "objective": (
            "Identify relapse-associated tumours with "
            "stiffness above 5 kPa and cytokine abundance "
            "above the cytokine-specific cohort mean."
        ),
    },
}


# ------------------------------------------------------------------
# BENCHMARK VALIDATION
# Checks that questions and metadata are complete, unique, and correctly keyed.
# ------------------------------------------------------------------

def validate_benchmark_questions() -> None:
    """
    Confirm that the benchmark contains exactly 25 complete
    and uniquely identified questions.
    """

    expected_question_ids = {
        f"Q{number}"
        for number in range(1, 26)
    }

    actual_question_ids = set(
        BENCHMARK_QUESTIONS
    )

    if actual_question_ids != expected_question_ids:
        missing_ids = sorted(
            expected_question_ids
            - actual_question_ids
        )

        unexpected_ids = sorted(
            actual_question_ids
            - expected_question_ids
        )

        error_parts = []

        if missing_ids:
            error_parts.append(
                "Missing IDs: "
                + ", ".join(missing_ids)
            )

        if unexpected_ids:
            error_parts.append(
                "Unexpected IDs: "
                + ", ".join(unexpected_ids)
            )

        raise ValueError(
            "Invalid benchmark question IDs. "
            + " | ".join(error_parts)
        )

    invalid_questions = [
        question_id
        for question_id, question
        in BENCHMARK_QUESTIONS.items()
        if (
            not isinstance(question, str)
            or not question.strip()
        )
    ]

    if invalid_questions:
        raise ValueError(
            "Empty or invalid benchmark questions: "
            + ", ".join(invalid_questions)
        )

    duplicate_questions = {
        question
        for question
        in BENCHMARK_QUESTIONS.values()
        if list(
            BENCHMARK_QUESTIONS.values()
        ).count(question) > 1
    }

    if duplicate_questions:
        raise ValueError(
            "Duplicate benchmark question wording found."
        )

    metadata_ids = set(
        QUESTION_METADATA
    )

    if metadata_ids != expected_question_ids:
        raise ValueError(
            "QUESTION_METADATA must contain one entry "
            "for every benchmark question."
        )


# ------------------------------------------------------------------
# CLI SELF-TEST
# Validates the benchmark data and prints a per-category question count.
# ------------------------------------------------------------------

if __name__ == "__main__":
    validate_benchmark_questions()

    print(
        "Benchmark validation passed."
    )

    print(
        f"Number of questions: "
        f"{len(BENCHMARK_QUESTIONS)}"
    )

    for category_id, category in (
        BENCHMARK_CATEGORIES.items()
    ):
        print(
            f"{category_id}. "
            f"{category['name']}: "
            f"{len(category['question_ids'])} questions"
        )