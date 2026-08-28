# ------------------------------------------------------------------
# MODULE OVERVIEW
# Loads secrets and builds the shared OpenAI client and Neo4j driver.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# IMPORTS
# Dotenv for .env loading, plus the Neo4j and OpenAI client constructors.
# ------------------------------------------------------------------
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase
from openai import OpenAI


# ------------------------------------------------------------------
# ENV FILE LOADING
# Locates and loads the project's .env file, overriding existing variables.
# ------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(
    dotenv_path=ENV_PATH,
    override=True
)

# ------------------------------------------------------------------
# SECRET VALUES
# Reads the four required OpenAI and Neo4j secrets from the environment.
# ------------------------------------------------------------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

# ------------------------------------------------------------------
# MISSING SECRET CHECK
# Fails fast at import time if any required secret is missing.
# ------------------------------------------------------------------
missing_variables = [
    variable_name
    for variable_name, variable_value in {
        "OPENAI_API_KEY": OPENAI_API_KEY,
        "NEO4J_URI": NEO4J_URI,
        "NEO4J_USERNAME": NEO4J_USERNAME,
        "NEO4J_PASSWORD": NEO4J_PASSWORD,
    }.items()
    if not variable_value
]

if missing_variables:
    raise ValueError(
        "Missing environment variables: "
        + ", ".join(missing_variables)
    )

# Single source of truth for the OpenAI model used across the
# pipeline. Previously "gpt-5.1" was hardcoded separately in both
# backend/cypher_generator.py and backend/answer_generator.py.
CHAT_MODEL_NAME = "gpt-5.1"

# ------------------------------------------------------------------
# SHARED OPENAI/NEO4J CLIENTS
# Builds the single OpenAI client and Neo4j driver shared by other modules.
# ------------------------------------------------------------------
openai_client = OpenAI(
    api_key=OPENAI_API_KEY
)

neo4j_driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(
        NEO4J_USERNAME,
        NEO4J_PASSWORD
    )
)