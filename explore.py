import pandas as pd

df = pd.read_csv("day1_baseline.csv")

# sort by plain grade level, hardest first 
hardest = df.sort_values("plain_fk_grade", ascending=False)
print(hardest[["tech_fk_grade", "plain_fk_grade"]].head(10))

backwards = df[df["plain_fk_grade"] > df["tech_fk_grade"]]
print(f"\nPlain scored harder in {len(backwards)} of {len(df)} pairs "
      f"({len(backwards) / len(df):.0%})")