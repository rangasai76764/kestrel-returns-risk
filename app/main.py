import sys, joblib, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from features import *
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
ROOT = Path(__file__).resolve().parent.parent
B = joblib.load(ROOT/"model.joblib"); M, FEATS, REF, CATV = B["model"], B["feats"], B["ref"], B["cats"]
CU, PR = load_refs()
THRESHOLD = 0.15   # call threshold: net-positive above ~0.112, best on holdout around 0.15
LABEL = {"shield":"Shield member","payment_mode":"Payment mode","family":"Product family","discount_pct":"Discount",
 "customer_prior_returns":"Customer's earlier returns","prior_return_rate":"Customer's return rate","customer_prior_orders":"Customer's earlier orders",
 "promised_delivery_days":"Promised delivery days","is_gift":"Gift order","sales_channel":"Sales channel","net_value":"Order value",
 "price_ratio":"Price vs list","tenure_days":"Customer tenure","product_age_days":"Product age","unit_value":"Unit value","list_price_inr":"List price",
 "qty":"Quantity","hour":"Order hour","dow":"Day of week","no_address":"No address captured","warranty_months":"Warranty"}
app = FastAPI(title="Kestrel returns risk")

def score_frame(df):
    return M.predict_proba(df[FEATS])[:, 1]

def prep(rec):
    rec = dict(rec)
    for k in ("customer_id","sku","order_placed_at"):
        if not rec.get(k): raise HTTPException(422, f"missing field: {k}")
    if rec["sku"] not in set(PR.sku): raise HTTPException(422, f"unknown sku {rec['sku']}")
    sm = rec.pop("shield_member", None)          # customer-table fields must not clash with the merge
    for k in ("city","state","signup_date","family","model_name","list_price_inr","warranty_months","launch_date"): rec.pop(k, None)
    d = pd.DataFrame([{**{"qty":1,"discount_pct":0,"is_gift":"N","customer_prior_orders":0,"customer_prior_returns":0,
        "promised_delivery_days":5,"delivery_pincode":"000000","sales_channel":"web","payment_mode":"prepaid_upi"}, **rec}])
    if rec["customer_id"] in set(CU.customer_id):
        cust = CU[CU.customer_id == rec["customer_id"]].copy()
        if sm in ("Y","N"): cust["shield_member"] = sm
    else:
        cust = pd.DataFrame([{"customer_id":rec["customer_id"],"city":"NA","state":"NA",
            "signup_date":rec["order_placed_at"][:10],"shield_member":sm if sm in ("Y","N") else "N"}])
    if "order_value_inr" not in d: d["order_value_inr"] = np.nan
    d = build(d, cust, PR)
    if np.isnan(d.net_value.iloc[0]):
        p = PR.set_index("sku").list_price_inr[rec["sku"]]; d["net_value"] = p*d.qty*(1-d.discount_pct/100); d["price_ratio"]=d.net_value/(p*d.qty); d["unit_value"]=d.net_value/d.qty
    for c in CATV: d[c] = pd.Categorical(d[c].astype(str), categories=CATV[c])
    return d

@app.post("/predict")
def predict(rec: dict):
    d = prep(rec); p = float(score_frame(d)[0])
    deltas = []
    for f in FEATS:   # reason = how much the score drops if this one field were typical
        e = d.copy(); e[f] = pd.Categorical([REF[f]], categories=CATV[f]) if f in CATV else REF[f]
        deltas.append((f, p - float(score_frame(e)[0])))
    top = sorted([x for x in deltas if x[1] > 0.01], key=lambda x: -x[1])[:4]
    reasons = [f"{LABEL.get(f,f)} = {d[f].iloc[0]} raises risk by about {round(v*100)} points" for f, v in top]
    act = "Call to confirm before dispatch" if p >= THRESHOLD else "Dispatch normally"
    return {"order_id": rec.get("order_id"), "return_probability": round(p, 4), "action": act, "reasons": reasons or ["No single strong risk factor"],
            "note": f"About {round(p*100)} in 100 orders like this come back. Typical order: 11 in 100. Expected saving from a call: Rs {round(.35*1150*p-45)}."}

@app.get("/")
def home(): return FileResponse(ROOT/"app"/"index.html")
@app.get("/health")
def health(): return {"ok": True}