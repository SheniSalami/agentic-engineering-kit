# Corrections Are The Corpus
> The best eval set you have is every time the person said the model was wrong; quote the correction, never rebuild it.

Months of build sessions hold many moments where the person stopped a build and said what was wrong. Each one is already a labelled example: a piece of work, what was wrong with it, and the rule it broke, in the words of the one person whose judgement the exam measures.

Split the work in two. A script reads the conversation history (read only) and finds candidates: a model's turn followed by a person's turn with words of correction. Cast a wide net. A model may sort the candidates, but the label is the person's words, quoted, with the session and the time. Never a paraphrase, and never a model's guess of what the person would say.

Why: an exam whose labels a model wrote measures that model's opinion, and it passes any model that agrees with it. A rule with no real correction behind it keeps a thin exam until one arrives. The gap stays visible.

Source: Sheni Salami, rules for his build harness (undated)
Trust: `source kept by the author, not public`
Related: [[Freeze_A_Repaired_Bug_As_An_Anti_Answer]], [[An_Eval_Has_Three_Exits_And_Doubt_Goes_Toward_Red]], [[Fix_The_Rule_Not_The_Record]], [[iteration_moc]]
Tags: evals, corrections, labels
