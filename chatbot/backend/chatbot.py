"""
Complete pipeline for the HGSOC knowledge-graph chatbot.
"""

# ------------------------------------------------------------------
# MODULE OVERVIEW
# Orchestrates the full pipeline and translates every failure into a
# user-facing message.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# IMPORTS
# Timing, typing, the caught exception types, and the pipeline stage
# functions.
# ------------------------------------------------------------------
from time import perf_counter
from typing import Any

from neo4j.exceptions import Neo4jError
from openai import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    RateLimitError,
)

from backend.answer_generator import generate_biological_answer
from backend.cypher_generator import generate_cypher
from backend.database import run_query
from backend.validator import validate_cypher


# ------------------------------------------------------------------
# QUESTION LENGTH CAP
# Hard cap on incoming question length, enforced before any API call.
# ------------------------------------------------------------------
MAX_QUESTION_LENGTH = 500


# ------------------------------------------------------------------
# PIPELINE ORCHESTRATION
# Runs the full question-to-answer pipeline and always returns a result dict.
# ------------------------------------------------------------------
def ask_hgsoc_graph(question: str) -> dict[str, Any]:
    """
    Run the complete HGSOC chatbot pipeline.

    Pipeline:
    1. Validate the natural-language question.
    2. Generate Cypher.
    3. Validate the generated Cypher.
    4. Execute the query against Neo4j.
    5. Generate a grounded biological interpretation.
    """

    start_time = perf_counter()

    output: dict[str, Any] = {
        "success": False,
        "question": question,
        "cypher": None,
        "validation_passed": False,
        "validation_message": None,
        "results": None,
        "answer": None,
        "error": None,
        "technical_error": None,
        "runtime_seconds": None,
    }

    try:
        if not isinstance(question, str):
            raise TypeError(
                "The biological question must be supplied as text."
            )

        cleaned_question = question.strip()

        if not cleaned_question:
            raise ValueError(
                "Enter a biological question."
            )

        if len(cleaned_question) > MAX_QUESTION_LENGTH:
            raise ValueError(
                "The biological question must not exceed "
                f"{MAX_QUESTION_LENGTH} characters."
            )

        output["question"] = cleaned_question

        cypher = generate_cypher(cleaned_question)
        output["cypher"] = cypher

        if cypher == "SCHEMA_NOT_SUPPORTED":
            output["validation_message"] = (
                "The question is not supported by the current graph schema."
            )
            output["error"] = (
                "This question cannot be answered using the information "
                "currently stored in the HGSOC knowledge graph."
            )
            return output

        validation_passed, validation_message = validate_cypher(
            cypher
        )

        output["validation_passed"] = validation_passed
        output["validation_message"] = validation_message

        if not validation_passed:
            output["error"] = (
                "The generated query was rejected by the "
                "read-only Cypher validator."
            )
            return output

        results = run_query(cypher)
        output["results"] = results

        answer = generate_biological_answer(
            question=cleaned_question,
            cypher=cypher,
            results=results,
        )

        output["answer"] = answer
        output["success"] = True

        return output

    except AuthenticationError as error:
        output["error"] = (
            "The language-model service could not authenticate "
            "the request."
        )
        output["technical_error"] = repr(error)

    except RateLimitError as error:
        output["error"] = (
            "The language-model service is currently busy. "
            "Please try again shortly."
        )
        output["technical_error"] = repr(error)

    except APIConnectionError as error:
        output["error"] = (
            "The language-model service could not be reached."
        )
        output["technical_error"] = repr(error)

    except APIError as error:
        output["error"] = (
            "The language-model request could not be completed."
        )
        output["technical_error"] = repr(error)

    except Neo4jError as error:
        output["error"] = (
            "The knowledge-graph query could not be completed."
        )
        output["technical_error"] = repr(error)

    except (TypeError, ValueError) as error:
        output["error"] = str(error)
        output["technical_error"] = repr(error)

    except Exception as error:
        output["error"] = (
            "An unexpected error occurred while processing "
            "the question."
        )
        output["technical_error"] = (
            f"{type(error).__name__}: {error}"
        )

    finally:
        output["runtime_seconds"] = (
            perf_counter() - start_time
        )

    return output