# ------------------------------------------------------------------
# MODULE OVERVIEW
# Turns Neo4j results into a cautious, grounded biological write-up
# via the OpenAI API.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# IMPORTS
# Pandas, the shared OpenAI client/model name, and the answer system prompt.
# ------------------------------------------------------------------
import pandas as pd

from backend.config import CHAT_MODEL_NAME, openai_client
from backend.prompts import ANSWER_SYSTEM_PROMPT


# ------------------------------------------------------------------
# RESULT ROW CAP
# Caps how many result rows are ever passed to the LLM.
# ------------------------------------------------------------------
MAX_RESULT_ROWS_FOR_ANSWER = 200


# ------------------------------------------------------------------
# ANSWER GENERATION
# Builds the grounded prompt and calls the OpenAI API to produce the
# write-up.
# ------------------------------------------------------------------
def generate_biological_answer(
    question: str,
    cypher: str,
    results: pd.DataFrame
) -> str:
    """
    Generate a cautious biological interpretation grounded
    only in Neo4j results.
    """

    if not isinstance(results, pd.DataFrame):
        raise TypeError(
            "Results must be provided as a pandas DataFrame."
        )

    if results.empty:
        return (
            "Direct answer\n\n"
            "No matching records were returned by the "
            "Neo4j query.\n\n"
            "Interpretation\n\n"
            "The supplied graph query did not retrieve any "
            "records for this question.\n\n"
            "Limitations\n\n"
            "An empty result may reflect unavailable graph "
            "data, an unsupported graph path or a true lack "
            "of matching records."
        )

    results_for_answer = results.head(
        MAX_RESULT_ROWS_FOR_ANSWER
    )

    results_text = results_for_answer.to_string(
        index=False
    )

    results_truncated = (
        len(results) > MAX_RESULT_ROWS_FOR_ANSWER
    )

    user_prompt = f"""
BIOLOGICAL QUESTION

{question}

EXECUTED CYPHER QUERY

{cypher}

RESULT METADATA

Total rows returned: {len(results)}
Rows supplied for interpretation: {len(results_for_answer)}
Results truncated: {results_truncated}

RETURNED NEO4J RESULTS

{results_text}

Write a grounded scientific answer using these headings:

Direct answer

Interpretation

Limitations
"""

    response = openai_client.responses.create(
        model=CHAT_MODEL_NAME,
        instructions=ANSWER_SYSTEM_PROMPT,
        input=user_prompt
    )

    return response.output_text.strip()