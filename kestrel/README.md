# Kestrel Home — returns risk

## Run (clean machine, no API key, no internet needed after install)
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python -m app.train          # optional: rebuilds model.joblib, predictions.csv, evidence.json (~20 s)
    uvicorn app.main:app --port 8000
Open http://localhost:8000 (screen). API: `POST /predict` with one order as JSON (fields as in `test_unlabelled.csv`;
`order_value_inr` optional). No LLM/API is used anywhere, so there is nothing to fail without a key.

## Decisions I made (brief was ambiguous)
1. **Dropped `last_service_event_type`, `pickup_scheduled_at`, `source`.** They are written *after* the order ships / return is approved
   (every REVERSE_PICKUP row is a return; every INSTALL_DONE/DEMO_DONE row is a non-return; 1,191 of 1,300 pickup rows are returns).
   The test file has no pickups and a different event mix (INSTALL_BOOKED), so a model using them looks perfect on train and fails at dispatch.
2. **De-duplicated partner re-imports** (651 order_ids appear twice, all labelled returned=1, none in test). `source` would be a label leak.
3. **Fixed October-2025 order values** (stored x100 by the new gateway; detected by comparing to list price x qty x discount).
4. **Time-based validation** (train Apr25–Mar26, test Apr–Jun26), not random split.
5. **Timestamps**: UTC/IST mismatch only affects legacy resolution events, which I do not use.
6. Default pincode 000000 is a flag (`no_address`), not a location. City/state dropped (no gain).
7. Threshold 0.15 for "call before dispatch": a call pays for itself above ~11% risk (0.35 x Rs1,150 x p > Rs45).

## Result (holdout, see evidence.json)
AUC 0.75, accuracy 89% (predicting "no return" gives 88.5%). 95% accuracy is not reachable from this data.
Calling at the 0.15 threshold: ~Rs 33k net saving per quarter on ~2,200 orders; calling everyone: ~Rs 3k.
