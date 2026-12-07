# Submission form (draft — please copy into the official submission-form.md if the template differs)
- Expected score: AUC about 0.74–0.75 (time-split holdout 0.750); accuracy about 89%, not 95%. Reason: only ~11% of orders return; the data supports ranking, not near-perfect classification.
- AI tools used: Claude (chat) for analysis and code. Cost: [fill in]. Discarded: random-split validation, service/pickup/source features, hold-and-block policy.
- Assumptions: see README "Decisions I made".
- Known failure modes: new customers with no history; new SKUs; calibration is slightly low for mid-risk bands; ~1 in 3 flagged orders actually returns.
