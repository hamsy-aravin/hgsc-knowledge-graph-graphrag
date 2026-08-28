"""
master_table.py

Generate dissertation-ready evaluation tables from the completed
chatbot benchmark review.

Outputs
-------
master_evaluation_table.csv
master_evaluation_summary.csv
master_category_summary.csv
master_error_summary.csv
"""

import pandas as pd

from evaluation.paths import OUTPUT_DIR

# ------------------------------------------------------------------
# BENCHMARK PIPELINE STEP 4 (FINAL)
# Produces the dissertation-ready master, summary, category, and error tables.
# ------------------------------------------------------------------

# ==========================================================
# Paths
# ==========================================================

REVIEW_CSV = OUTPUT_DIR / "chatbot_benchmark_review.csv"

MASTER_TABLE_CSV = OUTPUT_DIR / "master_evaluation_table.csv"

SUMMARY_CSV = OUTPUT_DIR / "master_evaluation_summary.csv"

CATEGORY_CSV = OUTPUT_DIR / "master_category_summary.csv"

ERROR_CSV = OUTPUT_DIR / "master_error_summary.csv"


# ==========================================================
# Boolean helper functions
# ==========================================================

# ------------------------------------------------------------------
# BOOLEAN SPELLINGS
# Recognised spellings of TRUE/FALSE as they may appear in the review CSV.
# ------------------------------------------------------------------

TRUE_VALUES = {
    "true",
    "yes",
    "1",
    "pass",
}

FALSE_VALUES = {
    "false",
    "no",
    "0",
    "fail",
}


# ------------------------------------------------------------------
# PARSE BOOLEAN
# Tolerantly parses one review-column cell into True/False/None.
# ------------------------------------------------------------------

def parse_boolean(value):
    """
    Convert spreadsheet TRUE/FALSE values into Python bools.

    Returns
    -------
    True
    False
    None (blank / invalid)
    """

    if pd.isna(value):
        return None

    if isinstance(value, bool):
        return value

    value = str(value).strip().lower()

    if value in TRUE_VALUES:
        return True

    if value in FALSE_VALUES:
        return False

    return None


# ------------------------------------------------------------------
# TICK/CROSS RENDERING
# Renders a parsed boolean as a check/cross mark for the master table.
# ------------------------------------------------------------------

def tick(value):
    """
    Convert Boolean into dissertation tick/cross.
    """

    value = parse_boolean(value)

    if value is True:
        return "✓"

    if value is False:
        return "✗"

    return "—"


# ==========================================================
# Validation
# ==========================================================

# ------------------------------------------------------------------
# REQUIRED COLUMNS
# Every column that must be present in the loaded review CSV.
# ------------------------------------------------------------------

REQUIRED_COLUMNS = [

    "question_id",
    "category",
    "domain",
    "question",

    "validation_passed",
    "execution_success",

    "generated_runtime_seconds",

    "generated_row_count",
    "manual_row_count",

    "schema_correct",
    "logic_correct",
    "result_equivalent",
    "answer_grounded",
    "overall_correct",

    "error_category",
    "review_notes",
]


# ------------------------------------------------------------------
# MANUAL REVIEW COLUMNS
# The five Boolean columns filled in by a human or the LLM judge.
# ------------------------------------------------------------------

MANUAL_COLUMNS = [

    "schema_correct",
    "logic_correct",
    "result_equivalent",
    "answer_grounded",
    "overall_correct",
]


# ------------------------------------------------------------------
# VALIDATE REVIEW TABLE
# Guards against building dissertation tables from an incomplete review CSV.
# ------------------------------------------------------------------

def validate_review_table(df):

    missing = [
        c
        for c in REQUIRED_COLUMNS
        if c not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing required columns:\n"
            + "\n".join(missing)
        )

    if len(df) != 25:
        raise ValueError(
            f"Expected 25 benchmark questions "
            f"but found {len(df)}."
        )

    expected = {
        f"Q{i}"
        for i in range(1, 26)
    }

    actual = (
        df["question_id"]
        .astype(str)
        .str.upper()
        .str.strip()
    )

    if set(actual) != expected:
        raise ValueError(
            "Question IDs are not Q1-Q25."
        )

    incomplete = []

    for col in MANUAL_COLUMNS:

        reviewed = (
            df[col]
            .map(parse_boolean)
            .notna()
            .sum()
        )

        if reviewed != len(df):
            incomplete.append(
                f"{col}: "
                f"{reviewed}/{len(df)}"
            )

    if incomplete:

        raise ValueError(
            "Manual review incomplete:\n"
            + "\n".join(incomplete)
        )
 # ==========================================================
# Master evaluation table
# ==========================================================

# ------------------------------------------------------------------
# MASTER EVALUATION TABLE
# Builds the main per-question dissertation table, sorted by question number.
# ------------------------------------------------------------------

def create_master_table(df):
    """
    Create one dissertation-ready row for each benchmark
    question.
    """

    runtime = pd.to_numeric(
        df["generated_runtime_seconds"],
        errors="coerce",
    ).round(3)

    generated_rows = pd.to_numeric(
        df["generated_row_count"],
        errors="coerce",
    ).astype("Int64")

    manual_rows = pd.to_numeric(
        df["manual_row_count"],
        errors="coerce",
    ).astype("Int64")

    row_match = (
        generated_rows == manual_rows
    )

    table = pd.DataFrame({

        "Question_ID":
            df["question_id"]
            .astype(str)
            .str.upper()
            .str.strip(),

        "Category":
            df["category"],

        "Domain":
            df["domain"],

        "Question":
            df["question"],

        "Validation":
            df["validation_passed"].map(tick),

        "Execution":
            df["execution_success"].map(tick),

        "Schema_Correct":
            df["schema_correct"].map(tick),

        "Logic_Correct":
            df["logic_correct"].map(tick),

        "Result_Equivalent":
            df["result_equivalent"].map(tick),

        "Answer_Grounded":
            df["answer_grounded"].map(tick),

        "Overall_Correct":
            df["overall_correct"].map(tick),

        "Generated_Rows":
            generated_rows,

        "Manual_Rows":
            manual_rows,

        "Row_Count_Match":
            row_match.map(
                lambda x: "✓" if x else "✗"
            ),

        "Runtime_Seconds":
            runtime,

        "Error_Category":
            df["error_category"]
            .fillna("None")
            .replace("", "None"),

        "Review_Notes":
            df["review_notes"]
            .fillna("")
    })

    question_order = (
        table["Question_ID"]
        .str.replace(
            "Q",
            "",
            regex=False
        )
        .astype(int)
    )

    table = (
        table
        .assign(
            Question_Number=question_order
        )
        .sort_values(
            "Question_Number"
        )
        .drop(
            columns="Question_Number"
        )
        .reset_index(
            drop=True
        )
    )

    return table


# ==========================================================
# Generic metric calculator
# ==========================================================

# ------------------------------------------------------------------
# GENERIC METRIC CALCULATOR
# Reduces one Boolean review column into a correct/incorrect/total/percentage row.
# ------------------------------------------------------------------

def calculate_metric(
    df,
    column,
    metric_name,
):
    """
    Calculate one Boolean metric.
    """

    values = (
        df[column]
        .map(parse_boolean)
        .dropna()
    )

    total = len(values)

    correct = int(values.sum())

    incorrect = total - correct

    accuracy = (
        round(
            correct / total * 100,
            1,
        )
        if total
        else None
    )

    return {
        "Metric": metric_name,
        "Successful_or_Correct": correct,
        "Unsuccessful_or_Incorrect": incorrect,
        "Total": total,
        "Percentage": accuracy,
        "Unit": "%"
    }       


   # ==========================================================
# Overall summary table
# ==========================================================

# ------------------------------------------------------------------
# OVERALL SUMMARY TABLE
# Builds the whole-benchmark summary table of pass rates and runtime stats.
# ------------------------------------------------------------------

def create_overall_summary(df):
    """
    Create the overall benchmark evaluation summary.
    """

    summary = [

        calculate_metric(
            df,
            "validation_passed",
            "Cypher validation pass rate",
        ),

        calculate_metric(
            df,
            "execution_success",
            "Pipeline execution success",
        ),

        calculate_metric(
            df,
            "schema_correct",
            "Schema accuracy",
        ),

        calculate_metric(
            df,
            "logic_correct",
            "Logical query accuracy",
        ),

        calculate_metric(
            df,
            "result_equivalent",
            "Result equivalence accuracy",
        ),

        calculate_metric(
            df,
            "answer_grounded",
            "Grounded answer accuracy",
        ),

        calculate_metric(
            df,
            "overall_correct",
            "Overall chatbot accuracy",
        ),
    ]


    # ------------------------------------------------------
    # Row-count agreement
    # ------------------------------------------------------

    generated = pd.to_numeric(
        df["generated_row_count"],
        errors="coerce",
    )

    manual = pd.to_numeric(
        df["manual_row_count"],
        errors="coerce",
    )

    valid = (
        generated.notna()
        &
        manual.notna()
    )

    matches = (
        generated == manual
    )

    matched = int(
        matches[valid].sum()
    )

    total = int(
        valid.sum()
    )

    percentage = (
        round(
            matched / total * 100,
            1,
        )
        if total
        else None
    )

    summary.append({

        "Metric":
            "Generated/manual row-count agreement",

        "Successful_or_Correct":
            matched,

        "Unsuccessful_or_Incorrect":
            total - matched,

        "Total":
            total,

        "Percentage":
            percentage,

        "Unit":
            "%"
    })


    # ------------------------------------------------------
    # Runtime statistics
    # ------------------------------------------------------

    runtimes = pd.to_numeric(
        df["generated_runtime_seconds"],
        errors="coerce",
    ).dropna()

    if len(runtimes):

        runtime_metrics = [

            (
                "Mean runtime",
                runtimes.mean(),
            ),

            (
                "Median runtime",
                runtimes.median(),
            ),

            (
                "Minimum runtime",
                runtimes.min(),
            ),

            (
                "Maximum runtime",
                runtimes.max(),
            ),

            (
                "Runtime standard deviation",
                runtimes.std(),
            ),
        ]

        for name, value in runtime_metrics:

            summary.append({

                "Metric":
                    name,

                "Successful_or_Correct":
                    None,

                "Unsuccessful_or_Incorrect":
                    None,

                "Total":
                    len(runtimes),

                "Percentage":
                    round(
                        float(value),
                        3,
                    ),

                "Unit":
                    "seconds",
            })

    return pd.DataFrame(summary) 

# ==========================================================
# Category summary
# ==========================================================

# ------------------------------------------------------------------
# CATEGORY SUMMARY
# Groups the review table by biological category and reports per-category stats.
# ------------------------------------------------------------------

def create_category_summary(df):
    """
    Summarise benchmark performance by question category.
    """

    summaries = []

    grouped = (
        df
        .groupby("category", sort=True)
    )

    for category, group in grouped:

        total = len(group)

        overall = (
            group["overall_correct"]
            .map(parse_boolean)
        )

        schema = (
            group["schema_correct"]
            .map(parse_boolean)
        )

        logic = (
            group["logic_correct"]
            .map(parse_boolean)
        )

        execution = (
            group["execution_success"]
            .map(parse_boolean)
        )

        validation = (
            group["validation_passed"]
            .map(parse_boolean)
        )

        runtime = pd.to_numeric(
            group["generated_runtime_seconds"],
            errors="coerce"
        )

        summaries.append({

            "Category": category,

            "Questions": total,

            "Validation_Pass":
                int(validation.sum()),

            "Execution_Success":
                int(execution.sum()),

            "Schema_Correct":
                int(schema.sum()),

            "Logic_Correct":
                int(logic.sum()),

            "Overall_Correct":
                int(overall.sum()),

            "Overall_Accuracy_%":
                round(
                    overall.mean() * 100,
                    1
                ),

            "Mean_Runtime_s":
                round(
                    runtime.mean(),
                    3
                ),

            "Median_Runtime_s":
                round(
                    runtime.median(),
                    3
                )
        })

    summary = (
        pd.DataFrame(summaries)
        .sort_values("Category")
        .reset_index(drop=True)
    )

    return summary


# ==========================================================
# Pretty console printing
# ==========================================================

# ------------------------------------------------------------------
# PRINT SECTION HEADING
# Prints one dashed section heading to the terminal.
# ------------------------------------------------------------------

def print_section(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


# ------------------------------------------------------------------
# PRINT SUMMARY TABLES
# Prints the master table and all summaries to the terminal for quick review.
# ------------------------------------------------------------------

def print_summary_tables(
    master_table,
    overall_summary,
    category_summary,
    error_summary=None,
):
    """
    Print all evaluation tables to the terminal.
    """

    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 200)

    print_section("MASTER EVALUATION TABLE")
    print(master_table)

    print_section("OVERALL SUMMARY")
    print(overall_summary)

    print_section("CATEGORY SUMMARY")
    print(category_summary)

    if error_summary is not None:
        print_section("ERROR SUMMARY")
        print(error_summary)

# ==========================================================
# Error summary
# ==========================================================

# ------------------------------------------------------------------
# ERROR SUMMARY
# Counts how many questions fall into each error_category value.
# ------------------------------------------------------------------

def create_error_summary(df):
    """
    Summarise error categories observed during evaluation.
    """

    errors = (
        df["error_category"]
        .fillna("None")
        .replace("", "None")
    )

    summary = (
        errors
        .value_counts(dropna=False)
        .rename_axis("Error_Category")
        .reset_index(name="Count")
        .sort_values(
            ["Count", "Error_Category"],
            ascending=[False, True]
        )
        .reset_index(drop=True)
    )

    summary["Percentage"] = (
        summary["Count"] / len(df) * 100
    ).round(1)

    return summary


# ==========================================================
# CSV export
# ==========================================================

# ------------------------------------------------------------------
# CSV EXPORT
# Saves the four dissertation tables to their fixed paths in evaluation/outputs.
# ------------------------------------------------------------------

def export_tables(
    master_table,
    overall_summary,
    category_summary,
    error_summary,
):
    """
    Save all evaluation tables.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    master_table.to_csv(
        MASTER_TABLE_CSV,
        index=False,
    )

    overall_summary.to_csv(
        SUMMARY_CSV,
        index=False,
    )

    category_summary.to_csv(
        CATEGORY_CSV,
        index=False,
    )

    error_summary.to_csv(
        ERROR_CSV,
        index=False,
    )


# ==========================================================
# Main pipeline
# ==========================================================

# ------------------------------------------------------------------
# MAIN PIPELINE
# Loads and validates the review CSV, builds all four tables, and exports them.
# ------------------------------------------------------------------

def main():

    if not REVIEW_CSV.exists():
        raise FileNotFoundError(
            f"Review file not found:\n{REVIEW_CSV}"
        )

    df = pd.read_csv(REVIEW_CSV)

    validate_review_table(df)

    master_table = create_master_table(df)

    overall_summary = create_overall_summary(df)

    category_summary = create_category_summary(df)

    error_summary = create_error_summary(df)

    export_tables(
        master_table,
        overall_summary,
        category_summary,
        error_summary,
    )

    print_summary_tables(
        master_table,
        overall_summary,
        category_summary,
        error_summary,
    )

    print("\n")
    print("=" * 70)
    print("Evaluation completed successfully.")
    print("=" * 70)
    print(f"Master table      : {MASTER_TABLE_CSV}")
    print(f"Overall summary   : {SUMMARY_CSV}")
    print(f"Category summary  : {CATEGORY_CSV}")
    print(f"Error summary     : {ERROR_CSV}")


# ==========================================================
# Entry point
# ==========================================================

# ------------------------------------------------------------------
# ENTRY POINT
# Produces the final dissertation-ready CSVs when run directly.
# ------------------------------------------------------------------

if __name__ == "__main__":
    main()