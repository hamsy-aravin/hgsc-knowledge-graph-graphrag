"""
fill_review_decisions.py

Automatically reviews generated Cypher queries against
the manually written reference queries using OpenAI.

Updates:

- schema_correct
- logic_correct
- result_equivalent
- answer_grounded
- overall_correct
- error_category
- review_notes
"""

import json
import os
import time

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from evaluation.paths import OUTPUT_DIR, PROJECT_ROOT

# ------------------------------------------------------------------
# BENCHMARK PIPELINE STEP 3
# Uses an OpenAI LLM-as-judge to fill in the seven manual review columns.
# ------------------------------------------------------------------

# ==========================================================
# Paths
# ==========================================================

load_dotenv(PROJECT_ROOT / ".env")

REVIEW_FILE = OUTPUT_DIR / "chatbot_benchmark_review.csv"


# ==========================================================
# OpenAI
# ==========================================================

# ------------------------------------------------------------------
# LLM JUDGE CLIENT
# OpenAI client and model used to score generated Cypher against the reference.
# ------------------------------------------------------------------

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


MODEL = "gpt-5.1"


# ==========================================================
# Review columns
# ==========================================================

# ------------------------------------------------------------------
# REVIEW COLUMNS
# The seven manual-review columns this script is responsible for filling.
# ------------------------------------------------------------------

REVIEW_COLUMNS = [

    "schema_correct",
    "logic_correct",
    "result_equivalent",
    "answer_grounded",
    "overall_correct",
    "error_category",
    "review_notes",
]


# ==========================================================
# Valid error categories
# ==========================================================

# ------------------------------------------------------------------
# VALID ERROR CATEGORIES
# The fixed set of error_category labels the LLM judge is allowed to return.
# ------------------------------------------------------------------

VALID_ERROR_CATEGORIES = {

    "None",
    "Schema",
    "Logic",
    "Aggregation",
    "Filtering",
    "Ordering",
    "Missing Data",
    "Hallucination",
    "Grounding",
    "Execution",
    "Multiple",
}


# ==========================================================
# JSON schema expected from GPT
# ==========================================================

# ------------------------------------------------------------------
# EXPECTED JSON KEYS
# The keys required in every GPT JSON reply before it's trusted.
# ------------------------------------------------------------------

EXPECTED_KEYS = [

    "schema_correct",
    "logic_correct",
    "result_equivalent",
    "answer_grounded",
    "overall_correct",
    "error_category",
    "review_notes",
]


# ==========================================================
# Load review file
# ==========================================================

# ------------------------------------------------------------------
# LOAD REVIEW FILE
# Loads the review CSV, verifies its columns, and widens their dtype to object.
# ------------------------------------------------------------------

def load_review_table():

    if not REVIEW_FILE.exists():
        raise FileNotFoundError(
            f"Cannot find:\n{REVIEW_FILE}"
        )

    df = pd.read_csv(REVIEW_FILE)

    missing = [
        c
        for c in REVIEW_COLUMNS
        if c not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing review columns:\n"
            + "\n".join(missing)
        )

    # The seven manual-review columns are created empty in
    # create_review_table.py. An entirely blank column round-trips
    # through CSV as NaN and pandas infers it as float64. Later,
    # apply_review() assigns booleans (schema_correct, ...) and
    # strings (error_category, review_notes) into these columns.
    # Recent pandas versions (3.x) raise
    # "TypeError: Invalid value 'True' for dtype 'float64'" instead
    # of silently upcasting the column, so the dtype is widened to
    # object here to accept whatever value type each review column
    # actually holds.
    df[REVIEW_COLUMNS] = df[REVIEW_COLUMNS].astype(object)

    return df

# ==========================================================
# Review prompt
# ==========================================================

# ------------------------------------------------------------------
# LLM REVIEWER SYSTEM PROMPT
# Defines the LLM judge's role and the meaning of each review column.
# ------------------------------------------------------------------

SYSTEM_PROMPT = """
You are an expert Neo4j Cypher reviewer evaluating benchmark
queries for a bioinformatics knowledge graph.

Compare the generated Cypher against the manually written
reference query.

Evaluate semantic correctness rather than exact syntax.

Respond ONLY with valid JSON.

Definitions:

schema_correct:
Does the generated query use the correct node labels,
relationship types and properties?

logic_correct:
Does the query correctly implement the intended logic?

result_equivalent:
Would both queries return equivalent biological results?

answer_grounded:
Does the generated query avoid hallucinating schema
elements or unsupported biology?

overall_correct:
True only if all major aspects are correct.

error_category:
Choose exactly one of:

None
Schema
Logic
Aggregation
Filtering
Ordering
Missing Data
Hallucination
Grounding
Execution
Multiple

review_notes:
Brief explanation (1–2 sentences).
"""


# ==========================================================
# Prompt builder
# ==========================================================

# ------------------------------------------------------------------
# PROMPT BUILDER
# Assembles the per-question user prompt from one review-table row.
# ------------------------------------------------------------------

def build_prompt(row):

    return f"""
Question ID:
{row.question_id}

Category:
{row.category}

Domain:
{row.domain}

Question:
{row.question}

Objective:
{row.objective}

Generated Cypher:

{row.generated_cypher}

Manual Cypher:

{row.manual_cypher}

Validation Passed:
{row.validation_passed}

Execution Success:
{row.execution_success}

Generated Row Count:
{row.generated_row_count}

Manual Row Count:
{row.manual_row_count}

Return ONLY JSON.
"""


# ==========================================================
# Validate JSON response
# ==========================================================

# ------------------------------------------------------------------
# VALIDATE JSON RESPONSE
# Enforces that a parsed GPT JSON reply matches the expected shape and types.
# ------------------------------------------------------------------

def validate_response(data):

    for key in EXPECTED_KEYS:

        if key not in data:
            raise ValueError(
                f"Missing key: {key}"
            )

    for key in [

        "schema_correct",
        "logic_correct",
        "result_equivalent",
        "answer_grounded",
        "overall_correct",

    ]:

        if not isinstance(data[key], bool):
            raise ValueError(
                f"{key} must be boolean"
            )

    if (
        data["error_category"]
        not in VALID_ERROR_CATEGORIES
    ):
        raise ValueError(
            "Invalid error category"
        )

    if not isinstance(
        data["review_notes"],
        str,
    ):
        raise ValueError(
            "review_notes must be text"
        )

    return data


# ==========================================================
# GPT review
# ==========================================================

# ------------------------------------------------------------------
# GPT REVIEW CALL
# Calls the OpenAI API once per question and validates the JSON reply.
# ------------------------------------------------------------------

def review_question(
    row,
    max_attempts=3,
):

    prompt = build_prompt(row)

    for attempt in range(max_attempts):

        try:

            response = client.responses.create(
                model=MODEL,

                input=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
            )

            text = response.output_text.strip()

            data = json.loads(text)

            return validate_response(data)

        except Exception as exc:

            if attempt == max_attempts - 1:
                raise exc

            print(
                f"Retry {attempt+1}..."
            )

    raise RuntimeError(
        "Review failed."
    )

    # ==========================================================
# Resume support
# ==========================================================

# ------------------------------------------------------------------
# RESUME SUPPORT
# Treats a row as already reviewed once overall_correct is non-blank.
# ------------------------------------------------------------------

def review_complete(row):
    """
    Returns True if this question has already been reviewed.
    """

    return (
        pd.notna(row["overall_correct"])
        and str(row["overall_correct"]).strip() != ""
    )


# ==========================================================
# Apply GPT review
# ==========================================================

# ------------------------------------------------------------------
# APPLY GPT REVIEW
# Writes one validated review dict's seven values into the DataFrame in place.
# ------------------------------------------------------------------

def apply_review(df, index, review):

    for column in REVIEW_COLUMNS:
        df.at[index, column] = review[column]


# ==========================================================
# Save progress
# ==========================================================

# ------------------------------------------------------------------
# SAVE PROGRESS
# Overwrites the review CSV with the current DataFrame after every question.
# ------------------------------------------------------------------

def save_review_table(df):

    df.to_csv(
        REVIEW_FILE,
        index=False,
    )


# ==========================================================
# Review all unanswered questions
# ==========================================================

# ------------------------------------------------------------------
# REVIEW ALL UNANSWERED QUESTIONS
# Iterates every row, skips already-reviewed ones, and saves after each.
# ------------------------------------------------------------------

def review_dataset(df):

    total = len(df)

    completed = 0

    skipped = 0

    for index, row in df.iterrows():

        question = row["question_id"]

        if review_complete(row):

            skipped += 1

            print(
                f"[{question}] Already reviewed - skipping"
            )

            continue

        print(
            f"\nReviewing {question} "
            f"({index + 1}/{total})..."
        )

        review = review_question(row)

        apply_review(
            df,
            index,
            review,
        )

        save_review_table(df)

        completed += 1

        print(
            f"✓ {question} completed"
        )

    print("\n")
    print("=" * 60)
    print("Review complete")
    print("=" * 60)
    print(f"Completed : {completed}")
    print(f"Skipped   : {skipped}")
    print(f"Total     : {total}")

    return df


# ==========================================================
# Pre-checks
# ==========================================================

# ------------------------------------------------------------------
# PRE-CHECKS
# Short-circuits the LLM call for questions that failed validation or execution.
# ------------------------------------------------------------------

def automatic_review(row):
    """
    Handle obvious cases without calling the LLM.
    """

    validation = bool(row["validation_passed"])
    execution = bool(row["execution_success"])

    if not validation:
        return {
            "schema_correct": False,
            "logic_correct": False,
            "result_equivalent": False,
            "answer_grounded": False,
            "overall_correct": False,
            "error_category": "Execution",
            "review_notes": (
                "Cypher failed validation and could not "
                "be evaluated."
            ),
        }

    if not execution:
        return {
            "schema_correct": False,
            "logic_correct": False,
            "result_equivalent": False,
            "answer_grounded": False,
            "overall_correct": False,
            "error_category": "Execution",
            "review_notes": (
                "Query did not execute successfully."
            ),
        }

    return None


# ==========================================================
# Safe reviewer
# ==========================================================

# ------------------------------------------------------------------
# SAFE REVIEWER
# Wraps review_question() with the pre-check and exponential-backoff retry.
# ------------------------------------------------------------------

def safe_review_question(
    row,
    max_attempts=5,
):

    automatic = automatic_review(row)

    if automatic is not None:
        return automatic

    delay = 2

    for attempt in range(max_attempts):

        try:
            return review_question(row)

        except Exception as exc:

            print(
                f"Attempt {attempt + 1} failed:"
            )
            print(exc)

            if attempt == max_attempts - 1:
                raise

            print(
                f"Retrying in {delay} seconds..."
            )

            time.sleep(delay)

            delay *= 2

# ===========================================================
# Main
# ===========================================================

# ------------------------------------------------------------------
# MAIN
# Loads the review table, reviews every unreviewed question, and saves it.
# ------------------------------------------------------------------

def main():

    print("=" * 70)
    print("Loading benchmark review table...")
    print("=" * 70)

    df = load_review_table()

    print(f"Loaded {len(df)} benchmark questions .\n")

    df = review_dataset(df)
    save_review_table(df)

    print("\n")
    print("=" * 70)
    print("Review table successfully updated.")
    print("=" * 70)
    print(REVIEW_FILE)
# ===========================================================
# Entry point
# ===========================================================

# ------------------------------------------------------------------
# ENTRY POINT
# Updates the review CSV in place when this module is executed directly.
# ------------------------------------------------------------------

if __name__ == "__main__":
    main()