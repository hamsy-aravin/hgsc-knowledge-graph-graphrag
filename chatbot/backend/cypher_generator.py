# ------------------------------------------------------------------
# MODULE OVERVIEW
# Turns a natural-language question into Cypher via the OpenAI Responses API.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# IMPORTS
# Shared OpenAI client, model name, and the Cypher system prompt.
# ------------------------------------------------------------------
import re

from backend.config import CHAT_MODEL_NAME, openai_client
from backend.prompts import CYPHER_SYSTEM_PROMPT


# ------------------------------------------------------------------
# CYPHER CLEANUP
# Strips Markdown code fences and whitespace from the model's raw output.
# ------------------------------------------------------------------
def clean_cypher(text: str) -> str:
    """
    Remove Markdown fences and surrounding whitespace
    from model-generated Cypher.
    """

    if not isinstance(text, str):
        raise TypeError(
            "Generated Cypher must be returned as text."
        )

    cleaned = text.strip()

    cleaned = re.sub(
        r"^```(?:cypher)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(
        r"\s*```$",
        "",
        cleaned
    )

    return cleaned.strip()


# ------------------------------------------------------------------
# CYPHER GENERATION
# Calls the OpenAI API with the Cypher system prompt and cleans the
# returned query.
# ------------------------------------------------------------------
def generate_cypher(question: str) -> str:
    """
    Convert a natural-language biological question into
    Cypher.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError(
            "The biological question must be a "
            "non-empty string."
        )

    response = openai_client.responses.create(
        model=CHAT_MODEL_NAME,
        instructions=CYPHER_SYSTEM_PROMPT,
        input=question.strip()
    )

    generated_text = response.output_text

    return clean_cypher(
        generated_text
    )