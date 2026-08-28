"""
Create the manual benchmark-review table.

Run after:

    python -m evaluation.run_benchmark

Then run:

    python -m evaluation.create_review_table

Important:
This script creates the review CSV once. If the review CSV
already exists, the script stops to avoid overwriting manual
review work.
"""

import pickle
from typing import Any

import numpy as np
import pandas as pd

from evaluation.benchmark_questions import (
    BENCHMARK_QUESTIONS,
    QUESTION_METADATA,
)
from evaluation.paths import OUTPUT_DIR

# ------------------------------------------------------------------
# BENCHMARK PIPELINE STEP 2
# Builds the manual-review CSV from run_benchmark.py's saved outputs.
# ------------------------------------------------------------------

# ---------------------------------------------------------
# File paths
# ---------------------------------------------------------

GENERATED_OUTPUT_PATH = (
    OUTPUT_DIR
    / "generated_outputs.pkl"
)

MANUAL_OUTPUT_PATH = (
    OUTPUT_DIR
    / "manual_outputs.pkl"
)

REVIEW_OUTPUT_PATH = (
    OUTPUT_DIR
    / "chatbot_benchmark_review.csv"
)


# ---------------------------------------------------------
# File loading
# ---------------------------------------------------------

# ------------------------------------------------------------------
# LOAD BENCHMARK PICKLE
# Loads a saved benchmark pickle, erroring clearly if it's missing.
# ------------------------------------------------------------------

def load_pickle(path: Path) -> Any:
    """
    Load one saved benchmark output.

    Parameters
    ----------
    path:
        Path to the pickle file.

    Returns
    -------
    Any
        The Python object stored in the pickle file.
    """

    if not path.exists():
        raise FileNotFoundError(
            "Required benchmark file was not found:\n"
            f"{path}\n\n"
            "Run the benchmark first using:\n"
            "python -m evaluation.run_benchmark"
        )

    try:
        with path.open("rb") as file:
            return pickle.load(file)

    except Exception as error:
        raise RuntimeError(
            "The benchmark file could not be loaded:\n"
            f"{path}\n\n"
            f"{type(error).__name__}: {error}"
        ) from error


# ---------------------------------------------------------
# Cell normalisation
# ---------------------------------------------------------

# ------------------------------------------------------------------
# CELL NORMALISATION
# Converts one result-table cell into a stable, order-independent string.
# ------------------------------------------------------------------

def normalise_cell(value: object) -> str:
    """
    Convert one result-cell value into a stable string form.

    The function safely handles:

    - missing values
    - strings
    - integers
    - floating-point values
    - NumPy scalar values
    - lists
    - tuples
    - sets
    - NumPy arrays
    - dictionaries
    - nested collections

    Collection values are sorted where possible so that
    biologically equivalent outputs are not marked unequal
    merely because Neo4j returned list elements in a
    different order.
    """

    # -----------------------------------------------------
    # Dictionaries
    # -----------------------------------------------------

    if isinstance(value, dict):
        normalised_items = sorted(
            (
                str(key).strip(),
                normalise_cell(item_value),
            )
            for key, item_value
            in value.items()
        )

        return str(normalised_items)

    # -----------------------------------------------------
    # Lists, tuples, sets and arrays
    # -----------------------------------------------------

    if isinstance(
        value,
        (
            list,
            tuple,
            set,
            np.ndarray,
        ),
    ):
        if isinstance(value, np.ndarray):
            items = value.tolist()
        else:
            items = list(value)

        normalised_items = [
            normalise_cell(item)
            for item in items
        ]

        try:
            normalised_items = sorted(
                normalised_items
            )
        except TypeError:
            pass

        return str(normalised_items)

    # -----------------------------------------------------
    # Other array-like values
    # -----------------------------------------------------

    if (
        hasattr(value, "tolist")
        and not isinstance(
            value,
            (
                str,
                bytes,
            ),
        )
    ):
        try:
            converted_value = value.tolist()

            if converted_value is not value:
                return normalise_cell(
                    converted_value
                )

        except Exception:
            pass

    # -----------------------------------------------------
    # Missing values
    # -----------------------------------------------------

    try:
        missing_result = pd.isna(value)

        if isinstance(
            missing_result,
            (
                bool,
                np.bool_,
            ),
        ):
            if bool(missing_result):
                return "<MISSING>"

    except (
        TypeError,
        ValueError,
    ):
        pass

    # -----------------------------------------------------
    # Floating-point values
    # -----------------------------------------------------

    if isinstance(
        value,
        (
            float,
            np.floating,
        ),
    ):
        float_value = float(value)

        if np.isnan(float_value):
            return "<MISSING>"

        if np.isposinf(float_value):
            return "<POSITIVE_INFINITY>"

        if np.isneginf(float_value):
            return "<NEGATIVE_INFINITY>"

        return f"{float_value:.10g}"

    # -----------------------------------------------------
    # Integer values
    # -----------------------------------------------------

    if isinstance(
        value,
        (
            int,
            np.integer,
        ),
    ):
        return str(
            int(value)
        )

    # -----------------------------------------------------
    # Boolean values
    # -----------------------------------------------------

    if isinstance(
        value,
        (
            bool,
            np.bool_,
        ),
    ):
        return str(
            bool(value)
        )

    # -----------------------------------------------------
    # Text and remaining object types
    # -----------------------------------------------------

    return str(value).strip()


# ---------------------------------------------------------
# Column-name normalisation
# ---------------------------------------------------------

# ------------------------------------------------------------------
# COLUMN NAME NORMALISATION
# Lower-cases, strips, and space-to-underscores a column name for comparison.
# ------------------------------------------------------------------

def normalise_column_name(
    column_name: object
) -> str:
    """
    Convert one column name into a consistent comparable
    representation.
    """

    return (
        str(column_name)
        .strip()
        .lower()
        .replace(" ", "_")
    )


# ---------------------------------------------------------
# DataFrame normalisation
# ---------------------------------------------------------

# ------------------------------------------------------------------
# DATAFRAME NORMALISATION
# Puts a result DataFrame into canonical form for like-for-like comparison.
# ------------------------------------------------------------------

def normalise_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Normalise a result DataFrame for preliminary automated
    comparison.

    The function:

    1. standardises column names;
    2. sorts columns alphabetically;
    3. converts every cell into a stable string;
    4. sorts rows consistently;
    5. resets the index.

    This automated comparison is only preliminary. Manual
    biological review is still required because two outputs
    may be biologically equivalent while using different
    aliases, grouping structures or presentation formats.
    """

    if not isinstance(
        dataframe,
        pd.DataFrame,
    ):
        raise TypeError(
            "The supplied result must be a pandas DataFrame."
        )

    normalised = dataframe.copy()

    if normalised.empty:
        normalised.columns = [
            normalise_column_name(column)
            for column in normalised.columns
        ]

        return normalised.reset_index(
            drop=True
        )

    normalised.columns = [
        normalise_column_name(column)
        for column in normalised.columns
    ]

    duplicate_columns = (
        normalised.columns[
            normalised.columns.duplicated()
        ]
        .tolist()
    )

    if duplicate_columns:
        raise ValueError(
            "Duplicate columns were created during "
            "normalisation: "
            + ", ".join(
                duplicate_columns
            )
        )

    sorted_columns = sorted(
        normalised.columns
    )

    normalised = normalised[
        sorted_columns
    ]

    for column in normalised.columns:
        normalised[column] = (
            normalised[column]
            .map(normalise_cell)
        )

    sort_columns = list(
        normalised.columns
    )

    if sort_columns:
        try:
            normalised = (
                normalised
                .sort_values(
                    by=sort_columns,
                    kind="stable",
                    na_position="last",
                )
                .reset_index(
                    drop=True
                )
            )

        except Exception:
            row_strings = (
                normalised
                .astype(str)
                .agg(
                    "||".join,
                    axis=1,
                )
            )

            normalised = (
                normalised
                .assign(
                    __row_sort_key=row_strings
                )
                .sort_values(
                    by="__row_sort_key",
                    kind="stable",
                )
                .drop(
                    columns=[
                        "__row_sort_key"
                    ]
                )
                .reset_index(
                    drop=True
                )
            )

    return normalised


# ---------------------------------------------------------
# Automated comparison
# ---------------------------------------------------------

# ------------------------------------------------------------------
# EXACT MATCH CHECK
# True only if the normalised generated and manual DataFrames are identical.
# ------------------------------------------------------------------

def outputs_exactly_equal(
    generated_results: object,
    manual_results: object,
) -> bool:
    """
    Compare generated and manual result DataFrames after
    normalisation.

    Returns False when either result is not a DataFrame.

    A False result does not automatically mean the chatbot
    output is biologically incorrect. Manual evaluation is
    still required.
    """

    if not isinstance(
        generated_results,
        pd.DataFrame,
    ):
        return False

    if not isinstance(
        manual_results,
        pd.DataFrame,
    ):
        return False

    generated_normalised = (
        normalise_dataframe(
            generated_results
        )
    )

    manual_normalised = (
        normalise_dataframe(
            manual_results
        )
    )

    return generated_normalised.equals(
        manual_normalised
    )


# ------------------------------------------------------------------
# COLUMN NAMES MATCH CHECK
# Order-independent check that generated and manual results share column names.
# ------------------------------------------------------------------

def column_names_match(
    generated_results: object,
    manual_results: object,
) -> bool:
    """
    Check whether generated and manual outputs have the same
    normalised column names, regardless of column order.
    """

    if not isinstance(
        generated_results,
        pd.DataFrame,
    ):
        return False

    if not isinstance(
        manual_results,
        pd.DataFrame,
    ):
        return False

    generated_columns = sorted(
        normalise_column_name(column)
        for column in generated_results.columns
    )

    manual_columns = sorted(
        normalise_column_name(column)
        for column in manual_results.columns
    )

    return (
        generated_columns
        == manual_columns
    )


# ------------------------------------------------------------------
# ROW COUNT HELPER
# Returns len(results) for a DataFrame, or None otherwise.
# ------------------------------------------------------------------

def get_row_count(
    results: object,
) -> int | None:
    """
    Return the number of rows when the object is a DataFrame.
    """

    if isinstance(
        results,
        pd.DataFrame,
    ):
        return len(results)

    return None


# ---------------------------------------------------------
# Review-table creation
# ---------------------------------------------------------

# ------------------------------------------------------------------
# BUILD REVIEW TABLE
# Builds the full 25-row review DataFrame, leaving manual-review columns blank.
# ------------------------------------------------------------------

def create_review_table() -> pd.DataFrame:
    """
    Create one benchmark-review row per biological question.
    """

    generated_outputs = load_pickle(
        GENERATED_OUTPUT_PATH
    )

    manual_outputs = load_pickle(
        MANUAL_OUTPUT_PATH
    )

    if not isinstance(
        generated_outputs,
        dict,
    ):
        raise TypeError(
            "generated_outputs.pkl must contain a dictionary."
        )

    if not isinstance(
        manual_outputs,
        dict,
    ):
        raise TypeError(
            "manual_outputs.pkl must contain a dictionary."
        )

    missing_generated_ids = [
        question_id
        for question_id
        in BENCHMARK_QUESTIONS
        if question_id
        not in generated_outputs
    ]

    missing_manual_ids = [
        question_id
        for question_id
        in BENCHMARK_QUESTIONS
        if question_id
        not in manual_outputs
    ]

    if missing_generated_ids:
        raise KeyError(
            "Generated outputs are missing: "
            + ", ".join(
                missing_generated_ids
            )
        )

    if missing_manual_ids:
        raise KeyError(
            "Manual outputs are missing: "
            + ", ".join(
                missing_manual_ids
            )
        )

    review_rows = []

    for question_id, question in (
        BENCHMARK_QUESTIONS.items()
    ):
        generated = generated_outputs[
            question_id
        ]

        manual = manual_outputs[
            question_id
        ]

        if not isinstance(
            generated,
            dict,
        ):
            raise TypeError(
                f"Generated output for {question_id} "
                "must be a dictionary."
            )

        if not isinstance(
            manual,
            dict,
        ):
            raise TypeError(
                f"Manual output for {question_id} "
                "must be a dictionary."
            )

        metadata = QUESTION_METADATA[
            question_id
        ]

        generated_results = generated.get(
            "results"
        )

        manual_results = manual.get(
            "results"
        )

        generated_row_count = get_row_count(
            generated_results
        )

        manual_row_count = get_row_count(
            manual_results
        )

        row_count_matches = (
            generated_row_count
            == manual_row_count
            if (
                generated_row_count
                is not None
                and manual_row_count
                is not None
            )
            else False
        )

        exact_normalised_match = (
            outputs_exactly_equal(
                generated_results,
                manual_results,
            )
        )

        normalised_columns_match = (
            column_names_match(
                generated_results,
                manual_results,
            )
        )

        review_rows.append(
            {
                "question_id": question_id,
                "category": metadata[
                    "category"
                ],
                "domain": metadata[
                    "domain"
                ],
                "question": question,
                "objective": metadata[
                    "objective"
                ],

                "generated_cypher": (
                    generated.get(
                        "cypher"
                    )
                ),
                "manual_cypher": (
                    manual.get(
                        "query"
                    )
                ),

                "validation_passed": (
                    generated.get(
                        "validation_passed",
                        False,
                    )
                ),
                "execution_success": (
                    generated.get(
                        "success",
                        False,
                    )
                ),

                "generated_runtime_seconds": (
                    generated.get(
                        "runtime_seconds"
                    )
                ),

                "generated_row_count": (
                    generated_row_count
                ),
                "manual_row_count": (
                    manual_row_count
                ),

                "row_count_matches": (
                    row_count_matches
                ),
                "column_names_match": (
                    normalised_columns_match
                ),
                "exact_normalised_match": (
                    exact_normalised_match
                ),

                "generated_error": (
                    generated.get(
                        "error"
                    )
                ),
                "generated_technical_error": (
                    generated.get(
                        "technical_error"
                    )
                ),
                "manual_error": (
                    manual.get(
                        "error"
                    )
                ),

                "schema_correct": "",
                "logic_correct": "",
                "result_equivalent": "",
                "answer_grounded": "",
                "overall_correct": "",
                "error_category": "",
                "review_notes": "",
            }
        )

    review_table = pd.DataFrame(
        review_rows
    )

    return review_table


# ---------------------------------------------------------
# Output
# ---------------------------------------------------------

# ------------------------------------------------------------------
# MAIN ENTRY POINT
# Refuses to overwrite an existing review CSV; otherwise builds and saves it.
# ------------------------------------------------------------------

def main() -> None:
    """
    Create and save the manual benchmark-review CSV.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    if REVIEW_OUTPUT_PATH.exists():
        raise FileExistsError(
            "The review table already exists:\n"
            f"{REVIEW_OUTPUT_PATH}\n\n"
            "This protection prevents completed manual "
            "review work from being overwritten.\n\n"
            "To create a new table, first rename the old "
            "file, for example:\n\n"
            "mv "
            "evaluation/outputs/"
            "chatbot_benchmark_review.csv "
            "evaluation/outputs/"
            "chatbot_benchmark_review_old.csv"
        )

    review_table = create_review_table()

    review_table.to_csv(
        REVIEW_OUTPUT_PATH,
        index=False,
    )

    preview_columns = [
        "question_id",
        "generated_row_count",
        "manual_row_count",
        "row_count_matches",
        "column_names_match",
        "exact_normalised_match",
    ]

    print(
        "\nAUTOMATED PRELIMINARY COMPARISON\n"
    )

    print(
        review_table[
            preview_columns
        ].to_string(
            index=False
        )
    )

    total_questions = len(
        review_table
    )

    row_count_match_total = int(
        review_table[
            "row_count_matches"
        ].sum()
    )

    column_match_total = int(
        review_table[
            "column_names_match"
        ].sum()
    )

    exact_match_total = int(
        review_table[
            "exact_normalised_match"
        ].sum()
    )

    print(
        "\nPRELIMINARY TOTALS\n"
    )

    print(
        "Row-count matches: "
        f"{row_count_match_total}/"
        f"{total_questions}"
    )

    print(
        "Column-name matches: "
        f"{column_match_total}/"
        f"{total_questions}"
    )

    print(
        "Exact normalised matches: "
        f"{exact_match_total}/"
        f"{total_questions}"
    )

    print(
        "\nReview table saved to:"
    )

    print(
        REVIEW_OUTPUT_PATH
    )

    print(
        "\nComplete these columns manually:"
    )

    print(
        "- schema_correct"
    )
    print(
        "- logic_correct"
    )
    print(
        "- result_equivalent"
    )
    print(
        "- answer_grounded"
    )
    print(
        "- overall_correct"
    )
    print(
        "- error_category"
    )
    print(
        "- review_notes"
    )

    print(
        "\nUse TRUE or FALSE for the five manual "
        "Boolean review columns."
    )


# ------------------------------------------------------------------
# CLI ENTRY POINT
# Creates the manual-review CSV when this module is executed directly.
# ------------------------------------------------------------------

if __name__ == "__main__":
    main()