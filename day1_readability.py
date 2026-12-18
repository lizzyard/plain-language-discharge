import sys

import pandas as pd 
import textstat 

# loading the data 

def load_pairs(source_path, target_path, n=None):
    with open(source_path, encoding="utf-8") as f:
        technical = [line.strip() for line in f]
    with open(target_path, encoding="utf-8") as f:
        plain = [line.strip() for line in f]
    assert len(technical) == len(plain), "source/target line counts differ"
    df = pd.DataFrame({"technical": technical, "plain": plain})
    return df.head(n) if n else df

# scoring the text
def score(text):
    # takes one piece of text and returns a dictionary with three measurements 
    return {
        "fk_grade": textstat.flesch_kincaid_grade(text),
        "reading_ease": textstat.flesch_reading_ease(text),
        "words": textstat.lexicon_count(text),
    }
def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python day1_readability.py <source_file> <target_file>")

    df = load_pairs(sys.argv[1], sys.argv[2])
    print(f"Loaded {len(df)} pairs\n")

    tech = pd.DataFrame([score(t) for t in df["technical"]]).add_prefix("tech_")
    plain = pd.DataFrame([score(t) for t in df["plain"]]).add_prefix("plain_")
    results = pd.concat([df, tech, plain], axis=1)

    print("Average scores")
    print(f"    Technical grade level: {results.tech_fk_grade.mean():5.1f}   "
          f"reading ease: {results.tech_reading_ease.mean():5.1f}   "
          f"words: {results.tech_words.mean():6.0f}")
    print(f"    Plain     grade level: {results.plain_fk_grade.mean():5.1f}   "
          f"reading ease: {results.plain_reading_ease.mean():5.1f}   "
          f"words: {results.plain_words.mean():6.0f}")

    # reading a few pairs myself
    print("\n--- Example pair ---")
    row = results.iloc[72] # stats heavy abstract that FK misrates as grade 4.9
    print(f"TECHNICAL (grade {row.tech_fk_grade:.1f}):\n{row.technical[:600]}...\n")
    print(f"PLAIN (grade {row.plain_fk_grade:.1f}):\n{row.plain[:600]}...")
    # save results 
    results.to_csv("day1_baseline.csv", index=False)
    print("\nSaved per-example scores to day1_baseline.csv")

if __name__ == "__main__":
    main()