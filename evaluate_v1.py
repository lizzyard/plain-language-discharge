"""
Day 3: Evaluate prompt v1 on more examples, with resumable saving and SARI.

Usage:
    DATA=Data/data/data-1024
    python evaluate_v1.py $DATA/val.source $DATA/val.target 50

Outputs are saved to outputs/val_v1.csv (git-ignore the outputs/ folder).
Each example is saved as soon as it finishes, and rerunning skips examples
that are already saved - so a crash loses nothing and you never pay twice.
"""

import csv
import os
import sys

import evaluate
import pandas as pd
import textstat
from anthropic import Anthropic
from dotenv import load_dotenv

from simplify import SYSTEM_PROMPT, load_pairs  # reuse prompt v1 and the loader

load_dotenv()
client = Anthropic()

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 4000  # 1500 ran out on long abstracts
OUT_DIR = "outputs"


def call_model(text):
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": text}],
    )
    answer = "".join(b.text for b in response.content if b.type == "text").strip()
    return answer, response.stop_reason


def simplify_with_retry(text, retries=1):
    """Call the model; if the answer comes back empty, try again."""
    for attempt in range(retries + 1):
        answer, stop_reason = call_model(text)
        if answer:
            return answer, stop_reason
        if attempt < retries:
            print(f"  Empty output (stop reason: {stop_reason}), retrying...")
    print(f"  Still empty after retry (stop reason: {stop_reason})")
    return "", stop_reason


def output_path(source_path):
    split = os.path.basename(source_path).split(".")[0]  # "val" or "test"
    return os.path.join(OUT_DIR, f"{split}_v1.csv")


def load_saved(path):
    if not os.path.exists(path):
        return pd.DataFrame(columns=["idx", "technical", "plain", "model", "stop_reason"])
    # keep_default_na=False keeps empty outputs as "" instead of NaN
    return pd.read_csv(path, keep_default_na=False)


def append_row(path, row):
    is_new_file = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(row.keys()))
        if is_new_file:
            writer.writeheader()
        writer.writerow(row)


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: python evaluate_v1.py <source_file> <target_file> <num_examples>")

    n = int(sys.argv[3])
    pairs = load_pairs(sys.argv[1], sys.argv[2]).head(n)

    os.makedirs(OUT_DIR, exist_ok=True)
    path = output_path(sys.argv[1])
    done = set(load_saved(path)["idx"].astype(int))
    todo = [i for i in pairs.index if i not in done]
    print(f"{len(done)} already saved, {len(todo)} to run -> {path}\n")

    # 1. Generate (and save each result immediately)
    for count, i in enumerate(todo, start=1):
        print(f"Simplifying {count}/{len(todo)} (example {i})...")
        answer, stop_reason = simplify_with_retry(pairs.at[i, "technical"])
        append_row(path, {
            "idx": i,
            "technical": pairs.at[i, "technical"],
            "plain": pairs.at[i, "plain"],
            "model": answer,
            "stop_reason": stop_reason,
        })

    # 2. Evaluate only the examples asked for, and only successful outputs
    results = load_saved(path)
    results = results[results["idx"].astype(int) < n]
    ok = results[results["model"].str.strip() != ""]
    failed = len(results) - len(ok)

    print(f"\nEvaluated {len(ok)} of {len(results)} examples ({failed} failed, excluded)\n")

    print("Average FK grade / words")
    for col in ["technical", "plain", "model"]:
        grade = ok[col].apply(textstat.flesch_kincaid_grade).mean()
        words = ok[col].apply(textstat.lexicon_count).mean()
        print(f"  {col:<10} grade: {grade:5.1f}   words: {words:5.0f}")

    # 3. SARI: compares output against the source AND the human reference
    sari = evaluate.load("sari")
    sources = ok["technical"].tolist()
    references = [[ref] for ref in ok["plain"]]

    model_sari = sari.compute(sources=sources, predictions=ok["model"].tolist(),
                              references=references)["sari"]
    # Baseline: what SARI gives for just copying the source unchanged
    copy_sari = sari.compute(sources=sources, predictions=sources,
                             references=references)["sari"]

    print("\nSARI (higher is better, 0-100)")
    print(f"  Copy source unchanged (baseline): {copy_sari:5.1f}")
    print(f"  Model (prompt v1):                {model_sari:5.1f}")


if __name__ == "__main__":
    main()
