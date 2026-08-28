"""
Check whether chatbot answers are grounded in the Neo4j
results returned for each benchmark question.
"""

# ------------------------------------------------------------------
# STANDALONE GROUNDING CHECK
# Uses an LLM judge to verify generated answers are faithful to Neo4j results.
# ------------------------------------------------------------------

import json
import pickle
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from evaluation.paths import OUTPUT_DIR


# chatbot/ directory
CHATBOT_ROOT = Path(__file__).resolve().parents[1]

# .env is stored inside chatbot/
load_dotenv(CHATBOT_ROOT / ".env")

client = OpenAI()

MODEL = "gpt-5.1"

INPUT_FILE = (
    OUTPUT_DIR / "chatbot_benchmark_full_outputs.pkl"
)

OUTPUT_FILE = (
    OUTPUT_DIR / "answer_grounding_review.csv"
)


# ------------------------------------------------------------------
# GROUNDING JUDGE SYSTEM PROMPT
# Defines the grounding-only judgement, ignoring Cypher correctness.
# ------------------------------------------------------------------

SYSTEM_PROMPT = """
You are evaluating answer grounding in a bioinformatics
question-answering system.

For each question, you are given:
1. the user's biological question;
2. the Neo4j query results;
3. the natural-language answer generated from those results.

Determine whether the natural-language answer is grounded in
the supplied Neo4j results.

answer_grounded should be TRUE when:
- factual and numerical claims are supported by the results;
- entities and values reported in the answer occur in the results;
- the answer does not contradict the results;
- interpretation remains consistent with what the results establish.

answer_grounded should be FALSE when:
- entities, values or findings are invented;
- the answer contradicts the retrieved results;
- unsupported biological or causal claims are presented as findings;
- the answer materially misrepresents the results.

Do not judge whether the underlying Neo4j query was correct.
Do not compare against outside biological knowledge.
Evaluate only whether the answer faithfully represents the
retrieved evidence supplied to it.

Return ONLY valid JSON:

{
    "answer_grounded": true,
    "notes": "Brief explanation."
}
"""


# ------------------------------------------------------------------
# REVIEW ANSWER
# Calls the OpenAI API once per question to judge whether the answer is grounded.
# ------------------------------------------------------------------

def review_answer(question, results, answer):

    if isinstance(results, pd.DataFrame):
        results_text = results.to_string(index=False)
    else:
        results_text = str(results)

    prompt = f"""
QUESTION
{question}

NEO4J RESULTS
{results_text}

GENERATED ANSWER
{answer}
"""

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

    return json.loads(
        response.output_text.strip()
    )


# ------------------------------------------------------------------
# MAIN
# Reviews every question's grounding and saves results to a CSV.
# ------------------------------------------------------------------

def main():

    with open(INPUT_FILE, "rb") as f:
        outputs = pickle.load(f)

    rows = []

    question_ids = sorted(
        outputs.keys(),
        key=lambda x: int(x[1:]),
    )

    for i, qid in enumerate(
        question_ids,
        start=1,
    ):

        print(
            f"Reviewing {qid} "
            f"({i}/{len(question_ids)})..."
        )

        item = outputs[qid]

        review = review_answer(
            item["question"],
            item["results"],
            item["answer"],
        )

        rows.append({
            "question_id": qid,
            "answer_grounded":
                review["answer_grounded"],
            "notes":
                review["notes"],
        })

    df = pd.DataFrame(rows)

    df.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    grounded = int(
        df["answer_grounded"].sum()
    )

    total = len(df)

    print("\n" + "=" * 60)
    print("ANSWER GROUNDING")
    print("=" * 60)

    print(
        f"Grounded answers: "
        f"{grounded}/{total} "
        f"({grounded / total * 100:.1f}%)"
    )

    failed = df[
        ~df["answer_grounded"]
    ]

    if len(failed):

        print("\nUngrounded answers:")

        print(
            failed[
                ["question_id", "notes"]
            ].to_string(index=False)
        )

    else:

        print(
            "\nNo ungrounded answers detected."
        )

    print("\nSaved to:")
    print(OUTPUT_FILE)


# ------------------------------------------------------------------
# ENTRY POINT
# Runs main() when this module is executed directly.
# ------------------------------------------------------------------

if __name__ == "__main__":
    main()