import sys

import pandas as pd
import textstat
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

MODEL = "claude-haiku-5-5"

# Built from day 1 observations: human writers condensed, replaced jargon,
# and kept the direction of findings - but often dropped useful numbers
# and left some sentences too long
SYSTEM_PROMPT = """You rewrite medical research summaries for patients and the general public.

Rules:
- Write at a 6th to 8th grade reading level.
- Use short sentences (under 20 words each).
- Replace medical and statistical jargon with everyday words. If a medical term is needed, explain it briefly.
- Keep important numbers, but say them simply (for example, "about 1 in 4 fewer hospital visits" instead of "RR 0.73").
- Keep uncertainty. If the evidence is weak or not statistically clear, say so plainly (for example, "may help" or "we are not sure").
- Do not add any information that is not in the original.
- Be shorter than the original.
- Write in plain paragraphs. Do not use bullet points, headings, or markdown
- Write in the third person ('the researchers found')

Return only the rewritten summary, with no title or preamble."""

def simplify(text):
    response = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": text}],
    )
    # The response can contain several blocks (e.g. thinking + text).
    # Keep only the text blocks, which hold the actual answer.
    answer = "".join(block.text for block in response.content if block.type == "text")
    if not answer.strip():
        print(f"  Warning: no text returned (stop reason: {response.stop_reason})")
    return answer.strip()

def load_pairs(source_path, target_path):
    with open(source_path, encoding="utf-8") as f:
        technical = [line.strip() for line in f]
    with open(target_path, encoding="utf-8") as f:
        plain = [line.strip() for line in f]
    assert len(technical) == len(plain), "source/target line counts differ"
    return pd.DataFrame({"technical": technical, "plain": plain})

def main():
    if len(sys.argv) != 4:
        sys.exit("usage: python simplify.py <source_file> <target_file> <num_examples>")

    n = int(sys.argv[3])
    df = load_pairs(sys.argv[1], sys.argv[2]).head(n)

    outputs = []
    for i, text in enumerate(df["technical"]):
        print(f"Simplifying {i + 1}/{n}...")
        outputs.append(simplify(text))
    df["model"] = outputs

    for col in ["technical", "plain", "model"]:
        df[f"{col}_fk_grade"] = df[col].apply(textstat.flesch_kincaid_grade)
        df[f"{col}_words"] = df[col].apply(textstat.lexicon_count)

    print("\nAverage FK grade / words")
    for col in ["technical", "plain", "model"]:
        print(f" {col:<10} grade: {df[f'{col}_fk_grade'].mean():5.1f}   " f"words: {df[f'{col}_words'].mean():5.0f}")

    for i, row in df.iterrows():
        print(f"\n==== Example {i} ====")
        print(f"TECHNICAL (grade {row.technical_fk_grade:.1f}):\n{row.technical}\n")
        print(f"HUMAN PLAIN (grade {row.plain_fk_grade:.1f})\n{row.plain}\n")
        print(f"MODEL (grade {row.model_fk_grade:.1f}):\n{row.model}\n")

    df.to_csv("day2_outputs.csv", index=False)
    print("\nSaved to day2_outputs.csv")

if __name__ == "__main__":
    main()