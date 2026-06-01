"""
Simple eval: compare V1 (draft) vs V2 (after reflection) across 5 topics.

LLM-as-judge with:
  - 3-dimension rubric (clarity, argument, depth) on a 1-5 scale
  - Pairwise preference (V1 vs V2)
  - Position randomized to avoid bias

Outputs a terminal summary and a bar chart.
"""

import argparse
import json
import random
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dotenv import load_dotenv

from reflective_essay import CLIENT, generate_draft, reflect_on_draft, revise_draft

load_dotenv()

TOPICS = [
    "Should AI-generated art be eligible for copyright protection?",
    "Is universal basic income a viable solution to automation-driven unemployment?",
    "Should geoengineering be used to combat climate change?",
    "Should voting be mandatory in democratic countries?",
    "Is nuclear energy essential for a sustainable future?",
]

RUBRIC = ["clarity", "argument", "depth"]


# Score two essays blind and pick a preference.
def judge_pair(topic: str, essay_a: str, essay_b: str, model: str) -> dict:
    prompt = f"""You are an expert essay evaluator.

Two essays were written on: "{topic}".
Score each on a 1-5 scale for:
  - clarity: how clear and readable the writing is
  - argument: strength and logic of the argument
  - depth: specificity, examples, and nuance

Then pick the better essay overall ("A", "B", or "tie").

Return ONLY this JSON (no markdown):
{{
  "A": {{"clarity": int, "argument": int, "depth": int}},
  "B": {{"clarity": int, "argument": int, "depth": int}},
  "preference": "A" | "B" | "tie"
}}

Essay A:
\"\"\"{essay_a}\"\"\"

Essay B:
\"\"\"{essay_b}\"\"\"
"""
    response = CLIENT.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
    )
    content = re.sub(r"^```(?:json)?|```$", "", response.choices[0].message.content.strip(), flags=re.MULTILINE).strip()
    return json.loads(content)


# Run the workflow for a topic and score V1 vs V2 with position randomized.
def evaluate_topic(topic: str, judge_model: str) -> dict:
    draft   = generate_draft(topic)
    feedback = reflect_on_draft(draft)
    revised = revise_draft(draft, feedback)

    v1_is_a = random.random() < 0.5
    essay_a, essay_b = (draft, revised) if v1_is_a else (revised, draft)
    raw = judge_pair(topic, essay_a, essay_b, judge_model)

    v1 = raw["A"] if v1_is_a else raw["B"]
    v2 = raw["B"] if v1_is_a else raw["A"]
    pref = raw["preference"]
    if pref == "tie":
        winner = "tie"
    elif (pref == "A" and v1_is_a) or (pref == "B" and not v1_is_a):
        winner = "v1"
    else:
        winner = "v2"

    return {"topic": topic, "v1": v1, "v2": v2, "winner": winner}


# Print headline numbers and render a bar chart.
def report(results: list[dict], chart_path: str) -> None:
    n = len(results)
    avg_v1 = {d: sum(r["v1"][d] for r in results) / n for d in RUBRIC}
    avg_v2 = {d: sum(r["v2"][d] for r in results) / n for d in RUBRIC}
    delta  = {d: avg_v2[d] - avg_v1[d] for d in RUBRIC}
    v2_wins = sum(1 for r in results if r["winner"] == "v2")
    v1_wins = sum(1 for r in results if r["winner"] == "v1")
    ties    = sum(1 for r in results if r["winner"] == "tie")

    print("\n" + "=" * 50)
    print(f"  RESULTS  (n={n} topics)")
    print("=" * 50)
    print(f"  Pairwise:  V2 {v2_wins}  |  V1 {v1_wins}  |  tie {ties}")
    print(f"\n  {'dimension':<10} {'V1':>5} {'V2':>5} {'delta':>7}")
    for d in RUBRIC:
        print(f"  {d:<10} {avg_v1[d]:>5.2f} {avg_v2[d]:>5.2f} {delta[d]:>+7.2f}")
    print("=" * 50 + "\n")

    x = range(len(RUBRIC))
    width = 0.38
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar([i - width / 2 for i in x], [avg_v1[d] for d in RUBRIC], width, label="V1 (draft)", color="#a0aec0")
    ax.bar([i + width / 2 for i in x], [avg_v2[d] for d in RUBRIC], width, label="V2 (reflected)", color="#4c51bf")
    ax.set_xticks(list(x))
    ax.set_xticklabels(RUBRIC)
    ax.set_ylim(0, 5)
    ax.set_ylabel("Average judge score (1-5)")
    ax.set_title("Reflection Pattern: V1 vs V2")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=300)
    plt.close(fig)
    print(f"  Chart saved -> {chart_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare V1 vs V2 essays via LLM-as-judge.")
    parser.add_argument("--judge", default="openai:gpt-4o", help="Judge model id.")
    parser.add_argument("--chart", default="results.png", help="Output chart path.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    args = parser.parse_args()

    random.seed(args.seed)
    results = []
    for i, topic in enumerate(TOPICS, 1):
        print(f"[{i}/{len(TOPICS)}] {topic}")
        try:
            results.append(evaluate_topic(topic, args.judge))
        except Exception as exc:
            print(f"  ! skipped: {exc}")

    if results:
        report(results, args.chart)
