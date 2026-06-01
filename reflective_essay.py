"""
Reflective essay writer: draft -> reflect -> revise.
"""

import argparse

import aisuite as ai
from dotenv import load_dotenv

from utils import show_output

load_dotenv()
CLIENT = ai.Client()


# Generate an initial essay draft on the given topic.
def generate_draft(topic: str, model: str = "openai:gpt-4o") -> str:
    prompt = f"Write a well-structured essay on the following topic: {topic}"
    response = CLIENT.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=1.0,
    )
    return response.choices[0].message.content


# Critique the draft and return constructive feedback.
def reflect_on_draft(draft: str, model: str = "openai:o4-mini") -> str:
    prompt = f"""You are an expert essay critic.

Read the following essay and provide constructive feedback.
Address structure, clarity, argument strength, and writing style.
Be critical but helpful.

Essay:
{draft}
"""
    response = CLIENT.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=1.0,
    )
    return response.choices[0].message.content


# Rewrite the draft applying the reviewer feedback.
def revise_draft(original_draft: str, reflection: str, model: str = "openai:gpt-4o") -> str:
    prompt = f"""You are an expert essay editor.

Rewrite the essay below, addressing every point in the reviewer feedback.
Improve clarity, coherence, argument strength, and overall flow.
Return only the revised essay.

Original draft:
{original_draft}

Reviewer feedback:
{reflection}
"""
    response = CLIENT.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=1.0,
    )
    return response.choices[0].message.content


# Run the full draft -> reflect -> revise pipeline and display each step.
def run_workflow(topic: str) -> dict:
    draft   = generate_draft(topic)
    feedback = reflect_on_draft(draft)
    revised = revise_draft(draft, feedback)

    show_output("Step 1 - Draft",      draft,    background="#fff8dc", text_color="#333333")
    show_output("Step 2 - Reflection", feedback, background="#e0f7fa", text_color="#222222")
    show_output("Step 3 - Revision",   revised,  background="#f3e5f5", text_color="#222222")

    return {"draft": draft, "feedback": feedback, "revised": revised}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate, critique, and revise an essay.")
    parser.add_argument(
        "topic",
        nargs="?",
        default="Should AI-generated art be eligible for copyright protection?",
        help="Essay topic (wrap in quotes).",
    )
    args = parser.parse_args()
    run_workflow(args.topic)
