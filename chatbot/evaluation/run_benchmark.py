"""
Run the complete HGSOC chatbot benchmark.

Run from the main chatbot directory:

    python -m evaluation.run_benchmark
"""

import pickle
from time import perf_counter

import pandas as pd

from backend.chatbot import ask_hgsoc_graph
from backend.database import run_query
from evaluation.benchmark_questions import (
    BENCHMARK_QUESTIONS,
    QUESTION_METADATA,
    validate_benchmark_questions,
)
from evaluation.manual_queries import (
    EXPECTED_MANUAL_ROW_COUNTS,
    MANUAL_QUERIES,
    validate_manual_queries,
)
from evaluation.paths import OUTPUT_DIR

# ------------------------------------------------------------------
# BENCHMARK PIPELINE STEP 1
# Runs all 25 questions through the chatbot and manual Cypher, saving outputs.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# ENSURE OUTPUT FOLDER
# Creates the evaluation/outputs folder if it doesn't already exist.
# ------------------------------------------------------------------

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ------------------------------------------------------------------
# SAVE PICKLE OUTPUTS
# Serialises a Python object to a pickle file inside evaluation/outputs.
# ------------------------------------------------------------------

def save_pickle(
    value: object,
    filename: str,
) -> Path:
    """
    Save a Python object in the evaluation output folder.
    """

    output_path = OUTPUT_DIR / filename

    with output_path.open("wb") as file:
        pickle.dump(value, file)

    return output_path


# ------------------------------------------------------------------
# RUN GENERATED BENCHMARK
# Sends every question through the live chatbot and records status per question.
# ------------------------------------------------------------------

def run_generated_benchmark() -> dict[str, dict]:
    """
    Run every natural-language benchmark question through
    the complete chatbot pipeline.
    """

    generated_outputs: dict[str, dict] = {}

    total_questions = len(BENCHMARK_QUESTIONS)

    for index, (
        question_id,
        question,
    ) in enumerate(
        BENCHMARK_QUESTIONS.items(),
        start=1,
    ):
        print(
            f"\nRunning generated question "
            f"{question_id} ({index}/{total_questions})"
        )

        print(question)

        output = ask_hgsoc_graph(question)

        generated_outputs[question_id] = output

        status = (
            "SUCCESS"
            if output.get("success")
            else "FAILED"
        )

        runtime = output.get("runtime_seconds")

        runtime_text = (
            f"{runtime:.2f}s"
            if isinstance(runtime, (float, int))
            else "Unavailable"
        )

        results = output.get("results")

        row_count = (
            len(results)
            if isinstance(results, pd.DataFrame)
            else None
        )

        print(
            f"Status: {status}"
        )
        print(
            f"Validation passed: "
            f"{output.get('validation_passed', False)}"
        )
        print(
            f"Rows returned: {row_count}"
        )
        print(
            f"Runtime: {runtime_text}"
        )

        if not output.get("success"):
            print(
                f"Error: {output.get('error')}"
            )

            if output.get("technical_error"):
                print(
                    "Technical error: "
                    f"{output['technical_error']}"
                )

    return generated_outputs


# ------------------------------------------------------------------
# RUN MANUAL BENCHMARK
# Executes every gold-standard Cypher query directly against Neo4j.
# ------------------------------------------------------------------

def run_manual_benchmark() -> dict[str, dict]:
    """
    Execute every manually validated Cypher query.
    """

    manual_outputs: dict[str, dict] = {}

    total_queries = len(MANUAL_QUERIES)

    for index, (
        question_id,
        query,
    ) in enumerate(
        MANUAL_QUERIES.items(),
        start=1,
    ):
        print(
            f"\nRunning manual query "
            f"{question_id} ({index}/{total_queries})"
        )

        start_time = perf_counter()

        try:
            results = run_query(query.strip())

            runtime_seconds = (
                perf_counter() - start_time
            )

            expected_row_count = (
                EXPECTED_MANUAL_ROW_COUNTS[question_id]
            )

            actual_row_count = len(results)

            row_count_matches_expected = (
                actual_row_count == expected_row_count
            )

            manual_outputs[question_id] = {
                "success": True,
                "query": query.strip(),
                "results": results,
                "row_count": actual_row_count,
                "expected_row_count": expected_row_count,
                "row_count_matches_expected": (
                    row_count_matches_expected
                ),
                "error": None,
                "runtime_seconds": runtime_seconds,
            }

            print("Status: SUCCESS")
            print(
                f"Rows returned: {actual_row_count}"
            )
            print(
                f"Expected rows: {expected_row_count}"
            )
            print(
                "Expected row count matched: "
                f"{row_count_matches_expected}"
            )
            print(
                f"Runtime: {runtime_seconds:.3f}s"
            )

        except Exception as error:
            runtime_seconds = (
                perf_counter() - start_time
            )

            manual_outputs[question_id] = {
                "success": False,
                "query": query.strip(),
                "results": None,
                "row_count": None,
                "expected_row_count": (
                    EXPECTED_MANUAL_ROW_COUNTS[
                        question_id
                    ]
                ),
                "row_count_matches_expected": False,
                "error": (
                    f"{type(error).__name__}: {error}"
                ),
                "runtime_seconds": runtime_seconds,
            }

            print("Status: FAILED")
            print(
                f"Error: {type(error).__name__}: {error}"
            )

    return manual_outputs


# ------------------------------------------------------------------
# CREATE EXECUTION SUMMARY
# Combines generated and manual outputs into one summary row per question.
# ------------------------------------------------------------------

def create_execution_summary(
    generated_outputs: dict[str, dict],
    manual_outputs: dict[str, dict],
) -> pd.DataFrame:
    """
    Create one execution-summary row for every benchmark
    question.
    """

    summary_rows = []

    for question_id, question in (
        BENCHMARK_QUESTIONS.items()
    ):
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

        generated_row_count = (
            len(generated_results)
            if isinstance(
                generated_results,
                pd.DataFrame,
            )
            else None
        )

        manual_row_count = manual.get(
            "row_count"
        )

        row_count_matches_manual = (
            generated_row_count
            == manual_row_count
            if (
                generated_row_count is not None
                and manual_row_count is not None
            )
            else False
        )

        summary_rows.append(
            {
                "question_id": question_id,
                "category": metadata["category"],
                "domain": metadata["domain"],
                "question": question,
                "objective": metadata["objective"],
                "generated_success": generated.get(
                    "success",
                    False,
                ),
                "validation_passed": generated.get(
                    "validation_passed",
                    False,
                ),
                "generated_row_count": (
                    generated_row_count
                ),
                "manual_success": manual.get(
                    "success",
                    False,
                ),
                "manual_row_count": (
                    manual_row_count
                ),
                "expected_manual_row_count": (
                    manual.get(
                        "expected_row_count"
                    )
                ),
                "manual_row_count_matches_expected": (
                    manual.get(
                        "row_count_matches_expected",
                        False,
                    )
                ),
                "generated_row_count_matches_manual": (
                    row_count_matches_manual
                ),
                "generated_runtime_seconds": (
                    generated.get(
                        "runtime_seconds"
                    )
                ),
                "manual_runtime_seconds": (
                    manual.get(
                        "runtime_seconds"
                    )
                ),
                "generated_error": generated.get(
                    "error"
                ),
                "manual_error": manual.get(
                    "error"
                ),
            }
        )

    return pd.DataFrame(summary_rows)


# ------------------------------------------------------------------
# MAIN ENTRY POINT
# Runs the full benchmark, saves outputs, and prints a console summary.
# ------------------------------------------------------------------

def main() -> None:
    """
    Run and save the complete benchmark.
    """

    validate_benchmark_questions()
    validate_manual_queries()

    print(
        "\nBenchmark configuration validated."
    )

    print(
        "\nRunning generated chatbot benchmark..."
    )

    generated_outputs = (
        run_generated_benchmark()
    )

    print(
        "\nRunning manual Cypher benchmark..."
    )

    manual_outputs = (
        run_manual_benchmark()
    )

    execution_summary = (
        create_execution_summary(
            generated_outputs=generated_outputs,
            manual_outputs=manual_outputs,
        )
    )

    generated_path = save_pickle(
        generated_outputs,
        "generated_outputs.pkl",
    )

    manual_path = save_pickle(
        manual_outputs,
        "manual_outputs.pkl",
    )

    summary_path = (
        OUTPUT_DIR
        / "benchmark_execution_summary.csv"
    )

    execution_summary.to_csv(
        summary_path,
        index=False,
    )

    display_columns = [
        "question_id",
        "generated_success",
        "validation_passed",
        "generated_row_count",
        "manual_row_count",
        "generated_row_count_matches_manual",
    ]

    print(
        "\nBENCHMARK EXECUTION SUMMARY\n"
    )

    print(
        execution_summary[
            display_columns
        ].to_string(index=False)
    )

    question_count = len(
        execution_summary
    )

    generated_successes = int(
        execution_summary[
            "generated_success"
        ].sum()
    )

    validation_successes = int(
        execution_summary[
            "validation_passed"
        ].sum()
    )

    manual_successes = int(
        execution_summary[
            "manual_success"
        ].sum()
    )

    row_count_matches = int(
        execution_summary[
            "generated_row_count_matches_manual"
        ].sum()
    )

    print(
        "\nGenerated execution success: "
        f"{generated_successes}/{question_count}"
    )

    print(
        "Cypher validation success: "
        f"{validation_successes}/{question_count}"
    )

    print(
        "Manual-query execution success: "
        f"{manual_successes}/{question_count}"
    )

    print(
        "Generated/manual row-count matches: "
        f"{row_count_matches}/{question_count}"
    )

    print(
        "\nSaved files:"
    )
    print(generated_path)
    print(manual_path)
    print(summary_path)


# ------------------------------------------------------------------
# CLI ENTRY POINT
# Runs the full benchmark when this module is executed directly.
# ------------------------------------------------------------------

if __name__ == "__main__":
    main()