# AI Review Protocol

1. Keep model predictions separate from reference labels.
2. Compare every prediction with a validated reference decision.
3. Route incorrect predictions for correction.
4. Route correct but low-confidence predictions for manual review.
5. Record evidence and actionable feedback.
6. Report accuracy, macro F1, per-class performance, high-confidence accuracy and override rate.
7. Export final labels only after the review decision is recorded.

The included AI output is deterministic synthetic test data. It demonstrates evaluation mechanics; it is not evidence of a deployed production model.

