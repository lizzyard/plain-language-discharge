# Plain-language Discharge 

A medical text simplifier that rewrites technical health information in plain language and **flags any critical facts lost in the process**, such  as doses, warning signs and effect sizes. 

> **Status:** In progress. Days 1-2 complete (readability baseline, first LLM simplification). Next: larger evaluation with SARI, then prompt comparison and a faithfulness checker. 

> **Disclaimer:** This is a research and portfolio project, not a medical tool. Its output is not medical advice.

---

## The problem

Patients are sent home with medical instructions they can't understand. Additionally poor health literacy is linked to readmissions and medication mistakes.

Simplifying text with an LLM is easy. The hard part is checking that the simplified version doesn't drop important facts or change the meaning. For instance, without anybody noticing, certain text like a dose, a warning sign, or "how much a treatment helped" can completely disappear. This project still simplifies the text but focuses on checking the result. 

## Data 

I first started with the **Cochrane medical simplification dataset** (Devaraj et al., 2021, *Paragraph-level Simplification of Medical Texts*). It pairs each technical review abstract with a plain-language summary written by an expert. Because the pairs are human-written, I can compare my output against them.

| Version | Written for | Style |
| --- | --- | --- |
| **Technical** abstract | Doctors and researchers | Assumes medical and statistical knowledge (risk ratios, confidence intervals) |
| **Plain** summary | Patients and the public | Translates findings into everyday language |

This README uses the 480-pair test split. The dataset itself isn't included in this repo; you can download it from the paper's repository. 

---
## Day 1: readability baseline

Before simplifying anything, I measured how readable the existing text is, using Flesch-Kincaid grade level and Flesch reading ease. 

| | FK grade level | Reading ease | Avg. words |
| --- | --- | --- | --- |
| Technical abstracts | 11.4 | 39.6 | 348 |
| Human plain summaries | 13.5 | 36.0 | 214 |

*Higher grade = harder. Higher reading ease = easier.*

### Key finding: the formula gets it backwards

**In 74% of the pairs (354 of 480), Flesch-Kincaid rated the human plain summary as *harder* to read than the technical abstract**, even though the plain version is clearly easier for a non-expert. On average the formula scores plain summaries about 2 grades harder, and reading ease agrees. 

**Why technical text scores too low:** Flesch-Kincaid only measures sentence length and syllables per word. Statistical notation like `RR`, `CI`, `N =`, `0.73` and `95%` counts as many tiny one-syllable "words", which pulls the average down. One abstract full of odds ratios (row 72) scores **grade 4.9**, an elementary-school level, even though it's unreadable without statistics training.

**Why plain text scores too high:** the human summaries often use long, explanatory sentences. One runs about 60 words, chained together with semicolons. They also use multi-syllable everyday words like "educational" and "intensity". The formula penalizes both, even though the meaning is clear. 

### Other observations

- **Human writers condense:** Plain summaries are about 38% shorter on average. They keep the *direction* of each finding ("fewer emergency visits") but usually drop the numbers.
- **Some information is lost:** In one asthma-education review, the plain summary left out the study size (38 studies, 7,843 children), the effect size (about 27% fewer emergency visits), and the reduction in unscheduled doctor visits. Some simplification is reasonable, but *how much a treatment helped* is useful to patients. This is the kind of loss the faithfulness checker will flag. 
- **Not every "plain" summary is plain:** Some keep jargon like "statistically significant reduction" or "nursing-led inpatient unit", and some sentences would be clearer split in two.
- **Neither version reaches a patient-friendly level:** Patient materials are commonly recommended at about a 6th-8th grade reading level, and both sets average well above that. 

---
## Day 2: First LLM simplification (prompt v1)

I wrote a `simplify()` function that sends each technical abstract to Claude Haiku with a system prompt based on the Day 1 findings:

- Target a 6th-8th grade reading level with short sentences (human summaries were still around grade 13)
- Replace or briefly explain jargon (some human summaries kept terms like "statistically significant")
- Keep important numbers, stated simply (human summaries often dropped effect sizes)
- Keep uncertainty, and never add information that isn't in the source

### Preliminary results (5 Examples)

| | FK grade | Avg. words |
| --- | --- | --- |
Technical abstracts | 11.5 | 337 |
Human plain summaries | 13.0 | 155 |
**Model (prompt v1)** | **6.9** | **204** |

The sample is small, so these numbers are a first look rather than a conclusion. Because the model's output contains almost no statistical notation, Flesch-Kincaid is a fairer comparison here than it was on Day 1.

### Observations
- **Reached the target reading level** and kept effect sizes the human summaries dropped. In an asthma-education review, the model kept "about 27% fewer emergency room visits" and "about 21% fewer hospital stays."
- **Faithfulness error, in the less obvious direction.** In a malaria vaccine review, the source reports a clear effect (RR 0.38, 95% CI 0.26 to 0.57, roughly 62% fewer infections from one parasite type). The model wrote that "the exact size of the effect is uncertain." It made a solid result sound *weaker* and dropped the numbers. Errors can understate evidence, not just overstate it.
- **Inconsistent format.** Outputs used bullet points and markdown bold, while the others used paragraphs.
- **Mixed point of view.** Outputs switch between "Researchers reviewed..." and "We are not sure..."

These become the targets for prompt v2, which I'll compare against v1 on the same examples. 

---
## Day 3: Evaluation on 50 validation examples 

| | FK grade | Avg. words | Sari |
| --- | --- | --- | --- |
| Technical abstracts | 12.4 | 366 | - |
| Human plain summaries | 14.1 2-4 | (reference)
| Copy source unchanged | 12.4 | 366 | 41.7 |
| **Model (prompt v1)** | **7.7** | **218** | **38.9** |

0 of 50 outputs failed after raising the token limit and adding a retry

**Finding: SARI ranks copying the source above the model.** The model's output is about 4.7 grade levels easier and similar in length to the human summaries, yet scores lower on SARI than leaving the text unchanged. Likely reasons: copying receives full credit on SARI's deletion component; SARI rewards exact word overlap with a single human reference, so valid paraphrases are penalized; and the metric was designed for sentence-level simplification with multiple references, not single-reference paragraphs.

Together with the Day 1 Flesch-Kincaid result, this suggests standard automatic metrics are unreliable for medical text simplification, so this project evaluates whether key facts are preserved.

---
## Day 4: manually annotate 15 examples
**Manual audit (15 validation outputs):** 13/15 were rated easy to read, 5/15 were fully faithful to the original (technical text). Idx 2 changed a finding's meaning, idx 3 dropped a key fact, and the rest had small issues like late context, dropped odds ratios, miscalibrated certainty. 

**Prompt v2 (audit-driven fixes):** On the same 15 validation outputs, fully faithful summaries rose from 5/15 to 10/15, and dropped key facts fell from 6 to 0. The cost was longer, slightly harder output (218 → 278 words, grade 7.7 → 8.5). Two meaning changes persisted in both versions; both came from details the source leaves ambiguous or unstated, which prompt rules didn't prevent. This motivates an automated faithfulness check.

---
### Evaluation plan

Surface readability formulas are unreliable on medical text, so I can't judge the simplifier with Flesch-Kincaid alone. The evaluation will combine:
1. Readability measured more robustly (statistics stripped out, plus a vocabulary-based metric such as Dale-Chall)
2. Comparison against the human-written summaries 
3. A fact-level **faithfulness check** for dropped or changed information

---
## Roadmap

- [x] **Week 1, Day 1:** Readability baseline and metric analysis
- [X] **Week 1, Day 2:** LLM simplification (prompt v1) on a first sample
- [X] **Week 1:** Larger evaluation (SARI) and prompt comparison
- [ ] **Week 2:** Faithfulness checker (medications, doses, warnings, effect sizes) and its catch rate
- [ ] **Week 3:** API + web demo, deployed

## How to run


```bash
python -m venv .venv
# Windows: .venv\Scripts\activate macOS/Linux: source .venv/bin/activate
pip install pandas textstat anthropic python-dotenv
```


Create a `.env` file in the project folder (it is git-ignored):
```
ANTHROPIC_API_KEY=your-key-here
```


Then run:
```bash
python day1_readability.py <path>/test.source <path>/test.target
python explore.py
python simplify.py <path>/test.source <path>/test.target 5
python run_eval.py <path>/val.source <path>/val.target <amount of examples> <version (v1 or v2)>
```
