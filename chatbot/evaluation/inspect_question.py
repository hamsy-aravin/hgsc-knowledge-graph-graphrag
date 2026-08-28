"""
Inspect one benchmark question in detail.

Examples:

    python -m evaluation.inspect_question Q1
    python -m evaluation.inspect_question Q11
    python -m evaluation.inspect_question Q25
"""

import pickle
import sys

import pandas as pd

from evaluation.benchmark_questions import (
    BENCHMARK_QUESTIONS,
    QUESTION_METADATA,
)
from evaluation.paths import OUTPUT_DIR

# ------------------------------------------------------------------
# STANDALONE CLI DEBUG TOOL
# Prints one question's full pipeline trace for manual inspection.
# ------------------------------------------------------------------

GENERATED_OUTPUT_PATH = (
    OUTPUT_DIR / "generated_outputs.pkl"
)

MANUAL_OUTPUT_PATH = (
    OUTPUT_DIR / "manual_outputs.pkl"
)


# ------------------------------------------------------------------
# LOAD BENCHMARK PICKLE
# Loads a saved benchmark pickle, erroring clearly if it's missing.
# ------------------------------------------------------------------

def load_pickle(path: Path) -> object:
    """
    Load a saved benchmark output.
    """

    if not path.exists():
        raise FileNotFoundError(
            "Required benchmark file was not found:\n"
            f"{path}\n\n"
            "Run the benchmark first:\n"
            "python -m evaluation.run_benchmark"
        )

    with path.open("rb") as file:
        return pickle.load(file)


# ------------------------------------------------------------------
# PRINT SECTION HEADING
# Prints a dashed heading to visually separate each trace section.
# ------------------------------------------------------------------

def print_section(title: str) -> None:
    """
    Print a clearly separated terminal heading.
    """

    print("\n" + "=" * 80)
    print(title)
    print("=" * 80 + "\n")


# ------------------------------------------------------------------
# PRINT DATAFRAME
# Prints a result DataFrame in full, or falls back to a plain print().
# ------------------------------------------------------------------

def print_dataframe(value: object) -> None:
    """
    Print a DataFrame cleanly or show the supplied value.
    """

    if isinstance(value, pd.DataFrame):
        if value.empty:
            print("<EMPTY DATAFRAME>")
        else:
            print(
                value.to_string(
                    index=False
                )
            )
    else:
        print(value)


# ------------------------------------------------------------------
# ROW COUNT HELPER
# Returns len(value) for a DataFrame, or None otherwise.
# ------------------------------------------------------------------

def get_row_count(value: object) -> int | None:
    """
    Return the row count for a DataFrame.
    """

    if isinstance(value, pd.DataFrame):
        return len(value)

    return None


# ------------------------------------------------------------------
# MAIN
# Reads a question ID from argv and prints that question's full pipeline trace.
# ------------------------------------------------------------------

def main() -> None:
    """
    Display the generated and manual results for one
    benchmark question.
    """

    if len(sys.argv) != 2:
        raise ValueError(
            "Provide one benchmark question ID.\n\n"
            "Example:\n"
            "python -m evaluation.inspect_question Q11"
        )

    question_id = (
        sys.argv[1]
        .strip()
        .upper()
    )

    if question_id not in BENCHMARK_QUESTIONS:
        raise KeyError(
            f"Unknown benchmark question ID: {question_id}"
        )

    generated_outputs = load_pickle(
        GENERATED_OUTPUT_PATH
    )

    manual_outputs = load_pickle(
        MANUAL_OUTPUT_PATH
    )

    if question_id not in generated_outputs:
        raise KeyError(
            f"{question_id} is missing from generated outputs."
        )

    if question_id not in manual_outputs:
        raise KeyError(
            f"{question_id} is missing from manual outputs."
        )

    generated = generated_outputs[
        question_id
    ]

    manual = manual_outputs[
        question_id
    ]

    metadata = QUESTION_METADATA[
        question_id
    ]

    generated_results = generated.get(
        "results"
    )

    manual_results = manual.get(
        "results"
    )

    print_section(
        f"{question_id} — {metadata['domain']}"
    )

    print("QUESTION")
    print(
        BENCHMARK_QUESTIONS[
            question_id
        ]
    )

    print("\nOBJECTIVE")
    print(
        metadata["objective"]
    )

    print_section(
        "GENERATED CYPHER"
    )

    print(
        generated.get("cypher")
    )

    print_section(
        "MANUAL CYPHER"
    )

    print(
        manual.get("query")
    )

    print_section(
        "GENERATED RESULTS"
    )

    print_dataframe(
        generated_results
    )

    print_section(
        "MANUAL RESULTS"
    )

    print_dataframe(
        manual_results
    )

    print_section(
        "GENERATED BIOLOGICAL ANSWER"
    )

    print(
        generated.get("answer")
    )

    print_section(
        "EXECUTION SUMMARY"
    )

    print(
        "Generated success: "
        f"{generated.get('success')}"
    )

    print(
        "Validation passed: "
        f"{generated.get('validation_passed')}"
    )

    print(
        "Validation message: "
        f"{generated.get('validation_message')}"
    )

    print(
        "Generated row count: "
        f"{get_row_count(generated_results)}"
    )

    print(
        "Manual row count: "
        f"{get_row_count(manual_results)}"
    )

    runtime = generated.get(
        "runtime_seconds"
    )

    if isinstance(runtime, (float, int)):
        print(
            "Generated runtime: "
            f"{runtime:.3f} seconds"
        )
    else:
        print(
            "Generated runtime: unavailable"
        )

    print(
        "Generated error: "
        f"{generated.get('error')}"
    )

    print(
        "Technical error: "
        f"{generated.get('technical_error')}"
    )

    print(
        "Manual success: "
        f"{manual.get('success')}"
    )

    print(
        "Manual error: "
        f"{manual.get('error')}"
    )


# ------------------------------------------------------------------
# ENTRY POINT
# Runs main() when this module is executed directly.
# ------------------------------------------------------------------

if __name__ == "__main__":
    main()