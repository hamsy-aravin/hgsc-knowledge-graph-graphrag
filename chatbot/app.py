# ------------------------------------------------------------------
# HGSOC KNOWLEDGE GRAPH CHAT UI
# Streamlit app that runs the chat loop through backend.chatbot.ask_hgsoc_graph().
# ------------------------------------------------------------------

import pandas as pd
import streamlit as st

from backend.chatbot import (
    MAX_QUESTION_LENGTH,
    ask_hgsoc_graph
)
from backend.database import verify_neo4j_connection


# ------------------------------------------------------------------
# STREAMLIT PAGE CONFIG
# Sets the browser tab title/icon and renders the app title and description.
# ------------------------------------------------------------------
st.set_page_config(
    page_title="HGSOC Knowledge Graph Assistant",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.title("🧬 HGSOC Knowledge Graph Assistant")

st.caption(
    "A schema-grounded biological question-answering system "
    "using OpenAI, Neo4j and an HGSOC knowledge graph."
)


# ------------------------------------------------------------------
# SIDEBAR
# Connection status, graph data reference, example questions, and chat controls.
# ------------------------------------------------------------------
with st.sidebar:
    # ------------------------------------------------------------------
    # CONNECTION STATUS
    # Checks Neo4j connectivity on every page load and shows the result.
    # ------------------------------------------------------------------
    st.header("System status")

    try:
        if verify_neo4j_connection():
            st.success("Neo4j connected")
        else:
            st.error("Neo4j connection test failed")

    except Exception as error:
        st.error(
            f"Neo4j connection failed: {error}"
        )

    st.divider()

    # ------------------------------------------------------------------
    # AVAILABLE GRAPH DATA
    # Static reference list of the entity/relationship types in the graph.
    # ------------------------------------------------------------------
    st.header("Available graph data")

    st.markdown(
        """
        - Gene-expression correlations
        - Protein-abundance correlations
        - Tumour stiffness
        - Matrix index
        - Clinical outcomes
        - Overall survival
        - Relapse status
        - Treatment information
        - Cytokine abundance
        - Leukocyte markers
        - GO annotations
        - Matrisome classifications
        """
    )

    st.divider()

    # ------------------------------------------------------------------
    # EXAMPLE QUESTIONS
    # Curated questions covering the graph's main relationship types.
    # ------------------------------------------------------------------
    st.header("Example questions")

    example_questions = [
        (
            "Which genes are most positively correlated "
            "with tumour stiffness?"
        ),
        (
            "Which tumour samples relapsed?"
        ),
        (
            "How does tumour stiffness differ between "
            "relapse and relapse-free samples?"
        ),
        (
            "Which ECM proteins correlate most strongly "
            "with the matrix index?"
        ),
        (
            "Which cytokines are most abundant in "
            "high-stiffness tumours?"
        ),
    ]

    for example in example_questions:
        st.markdown(f"- {example}")

    st.divider()

    # ------------------------------------------------------------------
    # CLEAR CONVERSATION
    # Wipes the chat history and reruns the app to reset the visible chat.
    # ------------------------------------------------------------------
    if st.button(
        "Clear conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()


# ------------------------------------------------------------------
# CHAT HISTORY INIT
# Initialises the chat history in session state on first load.
# ------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []


# ------------------------------------------------------------------
# CHAT HISTORY REPLAY
# Redraws every prior turn, with data/Cypher/validation panels for assistant turns.
# ------------------------------------------------------------------
for message_index, message in enumerate(
    st.session_state.messages
):
    with st.chat_message(
        message["role"]
    ):
        st.markdown(
            message["content"]
        )

        if message["role"] == "assistant":
            results = message.get("results")

            if isinstance(results, pd.DataFrame):
                with st.expander(
                    "Retrieved Neo4j data"
                ):
                    st.dataframe(
                        results,
                        use_container_width=True,
                        hide_index=True
                    )

            cypher = message.get("cypher")

            if cypher:
                with st.expander(
                    "Generated Cypher"
                ):
                    st.code(
                        cypher,
                        language="cypher"
                    )

            validation_message = message.get(
                "validation_message"
            )

            if validation_message:
                with st.expander(
                    "Validation information"
                ):
                    st.write(
                        validation_message
                    )


# ------------------------------------------------------------------
# CHAT INPUT
# Question box capped at MAX_QUESTION_LENGTH.
# ------------------------------------------------------------------
question = st.chat_input(
    "Ask a biological question about the HGSOC graph",
    max_chars=MAX_QUESTION_LENGTH
)


# ------------------------------------------------------------------
# HANDLE SUBMITTED QUESTION
# Runs the text-to-Cypher-to-answer pipeline and displays the result.
# ------------------------------------------------------------------
if question:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner(
            "Generating Cypher, querying Neo4j and "
            "interpreting the results..."
        ):
            output = ask_hgsoc_graph(
                question
            )

        # ------------------------------------------------------------------
        # SUCCESS PATH
        # Renders the grounded answer plus data, Cypher and validation info.
        # ------------------------------------------------------------------
        if output["success"]:
            assistant_text = output["answer"]

            st.markdown(
                assistant_text
            )

            if isinstance(
                output["results"],
                pd.DataFrame
            ):
                with st.expander(
                    "Retrieved Neo4j data"
                ):
                    st.dataframe(
                        output["results"],
                        use_container_width=True,
                        hide_index=True
                    )

            with st.expander(
                "Generated Cypher"
            ):
                st.code(
                    output["cypher"],
                    language="cypher"
                )

            with st.expander(
                "Validation information"
            ):
                st.write(
                    output["validation_message"]
                )

            assistant_message = {
                "role": "assistant",
                "content": assistant_text,
                "results": output["results"],
                "cypher": output["cypher"],
                "validation_message": (
                    output["validation_message"]
                ),
            }

        # ------------------------------------------------------------------
        # FAILURE PATH
        # Surfaces the pipeline's error message and any generated Cypher.
        # ------------------------------------------------------------------
        else:
            assistant_text = (
                output["error"]
                or "The question could not be processed."
            )

            st.error(
                assistant_text
            )

            if output["cypher"]:
                with st.expander(
                    "Generated Cypher"
                ):
                    st.code(
                        output["cypher"],
                        language="cypher"
                    )

            assistant_message = {
                "role": "assistant",
                "content": assistant_text,
                "results": None,
                "cypher": output["cypher"],
                "validation_message": (
                    output["validation_message"]
                ),
            }

    # ------------------------------------------------------------------
    # PERSIST ASSISTANT TURN
    # Saves the assistant's turn to session state for replay on rerun.
    # ------------------------------------------------------------------
    st.session_state.messages.append(
        assistant_message
    )