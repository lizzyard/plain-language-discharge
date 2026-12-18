# Plain-language Discharge 

A medical text simplifier that rewrites technical health information in plain language and **flags any critical facts lost in the process**, such  as doses, warning signs and effect sizes. 

> **Status:** In progress. Day 1 (readability baseline) complete. Next: LLM-based simplification, then a faithfulness checker and web demo. 

> **Disclaimer:** This is a research and portfolio project, not a medical tool. Its output is not medical advice.

---

## The problem

Patients are sent home with medical instructions they can't understand, additionally poor health literacy is linked to readmissions and medication mistakes.

Simplifying text with an LLM is simple. The hard part is checking if the simplified version isn't removing words or changing the original meaning. For instance, without anybody noticing, certain text like a dose, a warning sign, or "how much a treatment helped" can completely disappear. This project still simplifies the text but emphasizes on checking the result. 

## Data 

I first started with the **Cochrane medical simplification dataset** (Devaraj et al., 2021, *Paragraph-level Simplification of Medical Texts*). It pairs each technical review abstract with a plain-language summary written by an expert. Because the pairs are human-written, I can compare my output against them.

| Version | Written for | Style |
| --- | --- | --- |
| **Technical** abstract | Doctors and researchers | Assumes medical and statistical knowledge (risk ratios, confidence interval) |
| **Plain** summary | Patients and the public | Translate findings into everyday language |

This README uses the 480-pair test split. The dataset itself isn't included in this repo; to see it check out the paper's repository to download it. 

---

## Day 1: readability baseline

Before simplifying anything, I measured how readable the existing text is, using Flesch-Kincaid grade level and Flesch reading ease. 

| | FK grade level | Reading ease | Avg. words |
| --- | --- | --- | --- |
| Technical abstracts | 11.4 | 39.6 | 348 |
| Human plain summaries | 13.5 | 36.0 | 214

*Higher grade = harder. Higher reading ease = easier.*

### Key finding: the formula gets it backwards

**In 74% of the pairs (354 of 480), Flesch-Kincaid rated the human plain summary as *harder* to read than the technical abstract**, even though the plain version is clearly easier for a non-expert. On average the formula scores plain summaries about 2 grades harder, and reading ease agrees. 

**Why technical text scores too low:** Flesch-Kincaid only measures sentence length and syllables per word. Statistical notation like 'RR', 'CI', 'N =', '0.73' and '95%' counts as many tiny one-syllable "words", which pulls the average down. One abstract full of odds ratios (row 72) scores **grade 4.9**, an elementary-school level, even though it's unreadable without statistics training.

**Why plain text scores too high:** the human summaries often use long, explanatory sentences. One runs about 60 words, chained together with semicolons. They also use multi-syllable everyday words like "educational" and "intensity". The formula penalizes both of those words, even though the meaning is clear. 

### Other observations

- **Human writers condense:** Plain summaries are about 38% shorter on average. They keep the *direction* of each finding ("fewer emergency visits") but usually drop the numbers.
- **Some information is lost:** In one asthma-education review, the plain summary left out the study size (38 studies, 7,843 children), the effect size (about 27% fewer emergency visits), and the reduction in unscheduled doctor visits. Simplifying can be necessary but patients knowing *how much a treatment helped* is more useful. This is the kind of loss the faithfulness checker will flag. 
- **Not every "plain" summary is plain:** Some keep jargon like "statistically significant reduction" or "nursing-led inpatient unit", and some sentences would be clearer split in two 
- **Neither version reaches a patient-friendly level:** Patient materials are commonly recommended at about a 6th-8th grade reading level, and both sets average well above that. 

### What this means for the project 

Surface readability formulas are unreliable on medical text, so I can't judge the simplifier with Flesch-Kincaid alone. The evaluation will combine:
1. Readability measured more robustly (statistics stripped out, plus a vocabulary-based metric such as Dale-Chall)
2. Comparison against the human-written summaries 
3. A fact-level **faithfulness check** for dropped or changed information

---

## Roadmap
- [x] **Week 1, Day 1:** Readability baseline and metric analysis
- [ ] **Week 1:** LLM simplification pipeline and prompt comparison
- [ ] **Week 2:** Faithfulness checker (medications, doses, warnings, effect sizes) and its catch rate
- [ ] **Week 3:** API + web demo, deployed

## How to run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate macOS/Linux: source .venv/bin/activate
pip install pandas textstat

python day1_readability.py <path>/test.source <path>/test.target
python explore.py
```
