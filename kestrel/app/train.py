"""python -m app.train  -> model.joblib, predictions.csv, evidence.json"""
import json, joblib, numpy as np, pandas as pd, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from features import *
from sklearn.ensemble import HistGradientBoostingClassifier as H
from sklearn.metrics import roc_auc_score, average_precision_score
ROOT = Path(__file__).resolve().parent.parent
FEATS = [f for f in NUM + CATS if f not in ("city", "state")]
mk = lambda: H(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, categorical_features="from_dtype",
               random_state=0, l2_regularization=1.0)
cu, pr = load_refs()
tr = pd.read_csv(D/"train.csv").drop_duplicates("order_id")   # partner_feed rows are re-imports
X = build(tr, cu, pr).sort_values("order_placed_at")
cut = pd.Timestamp("2026-04-01"); a, b = X[X.order_placed_at < cut], X[X.order_placed_at >= cut]
p = mk().fit(a[FEATS], a.returned).predict_proba(b[FEATS])[:, 1]; y = b.returned.values
ev = {"holdout": "train Apr25-Mar26, test Apr-Jun26 (time split)", "n": int(len(b)), "base_rate": float(y.mean()),
      "auc": float(roc_auc_score(y, p)), "avg_precision": float(average_precision_score(y, p)),
      "accuracy_at_0.5": float(((p > .5) == y).mean()), "accuracy_predict_none": float(1 - y.mean()), "policies": []}
for thr in [.08, .112, .15, .2, .3]:
    s = p >= thr
    ev["policies"].append({"threshold": thr, "called": int(s.sum()), "precision": float(y[s].mean()),
        "recall": float(y[s].sum()/y.sum()), "net_rs_per_quarter": float((.35*1150*y[s]-45).sum())})
ev["call_everyone_net_rs"] = float((.35*1150*y - 45).sum())
# final model on everything
m = mk().fit(X[FEATS], X.returned)
ref = {c: (X[c].mode()[0] if str(X[c].dtype) == "category" else float(X[c].median())) for c in FEATS}
joblib.dump({"model": m, "feats": FEATS, "ref": ref, "cats": {c: list(X[c].cat.categories) for c in CATS}}, ROOT/"model.joblib")
te = pd.read_csv(D/"test_unlabelled.csv"); T = build(te, cu, pr)
for c in CATS: T[c] = pd.Categorical(T[c].astype(str), categories=X[c].cat.categories)
sc = m.predict_proba(T[FEATS])[:, 1]
sub = pd.DataFrame({"order_id": te.order_id, "score": sc.round(6)}); sub.to_csv(ROOT/"predictions.csv", index=False)
ev["test_mean_score"] = float(sc.mean()); json.dump(ev, open(ROOT/"evidence.json", "w"), indent=1)
print(json.dumps(ev, indent=1)); print(sub.shape, sub.order_id.is_unique, set(sub.order_id) == set(pd.read_csv(D/"sample_submission.csv").order_id))
