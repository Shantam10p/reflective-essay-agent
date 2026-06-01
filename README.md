# Reflective Essay Agent

An agentic essay writer using the **reflection pattern** (draft → critique → revise), benchmarked with an LLM-as-judge evaluation.

![V1 vs V2 results](results.png)

## What is the reflection pattern?

A simple but powerful agentic design: instead of generating an answer in one shot, the agent **drafts**, then **critiques its own output**, then **revises** based on that critique. Each step is its own LLM call, often with a different model picked for the job.

This project applies it to essay writing:

```
topic ──► generate_draft ──► reflect_on_draft ──► revise_draft ──► final essay
            (gpt-4o)            (o4-mini)             (gpt-4o)
```

## Quickstart

```bash
pip install -r requirements.txt
cp .env.example .env        # then add your OPENAI_API_KEY

# Run the full draft → reflect → revise workflow
python reflective_essay.py "Should AI-generated art be eligible for copyright protection?"

# Run the evaluation across 5 topics
python evaluate.py
```

## Evaluation

To check whether reflection actually improves quality (or just changes the output), `evaluate.py` runs both versions side by side and scores them with an LLM-as-judge.

**Setup**

| | |
|---|---|
| Topics | 5 (ethics, policy, science, education) |
| Rubric | clarity, argument, depth — each scored 1–5 |
| Preference | pairwise A vs B vs tie |
| Judge | `openai:gpt-4o`, `temperature=0.0` |
| Bias control | essay positions randomized per topic |

**How it works**

1. For each topic, generate V1 (one-shot draft) and V2 (after reflection).
2. Randomly assign V1/V2 to slots A and B — the judge never knows which is which.
3. The judge scores both essays and picks a preference.
4. Unscramble positions and aggregate across topics.

**Results**

See the chart above. Three numbers worth highlighting:

- **Pairwise win rate** — how often V2 beat V1 (per the terminal summary).
- **Average score lift** — per-dimension improvement from V1 to V2.
- **Biggest gain** — which dimension benefitted most from reflection.

Re-run `python evaluate.py` to regenerate the chart and refresh the numbers.

## Project layout

```
reflective_essay.py   # the 3-step workflow (draft, reflect, revise)
evaluate.py           # LLM-as-judge eval across 5 topics
utils.py              # console output helper
.env.example          # template for the OpenAI key
requirements.txt      # minimal dependencies
results.png           # latest eval chart
```

## Limitations

- The judge model is OpenAI; the writers are also OpenAI. For stronger evidence, use a cross-provider judge (e.g. Claude) to reduce self-preference bias.
- Sample size is small (n=5). Useful for a demo, not for strong claims.
- The rubric is intentionally simple — three dimensions, 1–5 scale. Easy to interpret, but coarse-grained.

## Built on

`aisuite` · `openai` · `matplotlib` · `python-dotenv`
