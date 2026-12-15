# Comparing three investigation designs

Evaluation needs a fixed answer sheet and consistent scoring rules. Each system receives the same incident source and provider. The evaluator scores canonical labels and evidence sets, counts abstentions and measures elapsed time. Related variants stay in one split.

## Follow the implementation

Open [benchmarks/evaluate.py](../../benchmarks/evaluate.py) and locate `metrics`. Follow the input through the code and compare the outcome.

> One correct citation and one extra → citation precision 1/2; recall depends on required IDs

## Failure to recognize

A perfect score from a rule provider built around the fixture vocabulary offers little evidence about live-model generalization.

## Interview practice

**How is macro F1 calculated?** Compute F1 per observed truth or predicted label and average equally across labels.

**What is leakage between variants?** A nearly identical scenario in both dev and test can make the test resemble memorization.

**How do you interpret P95 with 20 cases?** Nearest-rank P95 is the 19th ordered value. It is noisy at that sample size.

## Exercise

Add a hard negative to a development family and measure the false diagnosis rate.

## Revision note

Compute F1 per observed truth or predicted label and average equally across labels.
