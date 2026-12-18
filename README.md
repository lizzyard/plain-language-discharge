# Problem: Patients are sent home with instructions they can't understand, additionally poor health literacy is linked to readmissions and medication mistakes

# Day 1: Observations 
# technical: The abstract of a Cochrane review, written by researchers for other experts like doctors and scientists. It assumes you know medical and statistical terms
# plain: the plain-language summary of the same review, but written for the general public and patients. It explains the same findings in simple words, without assuming medical background 


# The first pair I observed was a technical with a grade level of 10.2 and a plain with a grade level of 18.8. 

# The first thing I noticed was the grade dropped by 8.6 levels. I found it odd that the plain text was scored harder than the technical text despite the plain text being easier to read. 

# Why did the technical text score low? It's because it used abbreviations like RR, CI, N, =, 0.73, and 95%. The formula counts each of these as a "word" with little syllables. Those words pull down the average syllables per word, making the text seem simple to the formula. So a problem with this is a reader needs to know what a risk ratio and a confidence interval are to understand the technical text but the formula doesn't know that. 

# Why did the plain text score high? The first sentence is almost 20 words long, the formula punishes long sentences heavily. It implements words like "educational", "programmes", "statistically", "significant", and "intensity". While it does avoid statistics, the formula views it as difficult. 

# Conclusion
# 1. The readibility formulas can be easily fooled by numbers and abbreviations
# 2. Not every human plain summary is actually plain. The pair I picked kept statistically, significant reduction which a patient might not understand. If it was shortened to two to three sentences it would be more helpful. 
# 3. Observing what got dropped, I saw the plain version left out the study size (38 studies involving 7843 children), the size of the effect(about 27% fewer ER visits), and the drop in unscheduled doctor visits. I think simplifying some of it is reasonable, but "how much it helped" is useful to patients. This will be the kind of loss my faithfulness checker will flag 

# checking averages on all pairs not just one
# found that in 74% of pairs, Flesch-Kincaid rated the human plain summary as harder than the technical abstract. This means that the first example isn't a fluke and shows that this formula is unreliable on this kind of text. 

# for instance row 72 has a technical text with a grade of 4.9 (elementary level) and a plain with a grade level of 18.8. After looking at the abstract it's clear that the technical was graded more simpler because of the amount of abbreviations and numbers in the text. Whereas the plain text uses words like patients sent to a nursing led inpatient unit, which the reader might not know what exactly that is. 

# Day 1 baseline 
# Technical abstracts: grade level - 11.4, reading ease 39.6, words - 348
# Human plain summaries: grade level - 13.5, reading ease 36.0, words - 214
# what this means: on average Flesh-Kincaid rates the plain summaries about 2 grades harder than the technical abstracts. Reading ease agrees since lower means harder. Both formulas get it backwards which connects to the 74% finding. Additionally, plain summaries are about 38% shorter and neither versions aren't graded as patient-friendly level (around 6th to 8th grade). 
