"""Generate the extended dataset matrix: 5 shapes x sizes, plus JSON/CSV/YAML serializations."""
import csv
import io
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data_ext"
OUT = ROOT / "out_ext"
DATA.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

try:
    import yaml
    HAVE_YAML = True
except Exception:
    HAVE_YAML = False

CUR = ["AED", "USD", "EUR", "GBP", "SAR"]
DIRN = ["debit", "credit"]
STAT = ["settled", "pending", "reversed"]
CHAN = ["card", "transfer", "direct_debit", "atm", "wallet"]
MERCH = ["Carrefour UAE", "DEWA", "Emirates NBD", "Noon", "Talabat",
         "Etisalat", "ADNOC", "Amazon AE", "Dubai Taxi", "Salik"]
CITY = ["Dubai", "Abu Dhabi", "Sharjah", "Ajman"]
CAT = ["groceries", "utilities", "transport", "dining", "shopping", "fees"]


def dt(rng):
    return (datetime(2026, 1, 1) + timedelta(seconds=rng.randint(0, 60 * 60 * 24 * 180))).isoformat() + "Z"


def row_uniform(i, rng):
    return {"txn_id": f"TXN{i:08d}", "account_id": f"AE{rng.randint(10**13, 10**14 - 1)}",
            "posted_at": dt(rng), "amount": round(rng.uniform(1, 25000), 2),
            "currency": rng.choice(CUR), "direction": rng.choice(DIRN),
            "mcc": f"{rng.randint(1000, 9999)}", "counterparty": rng.choice(MERCH),
            "channel": rng.choice(CHAN), "status": rng.choice(STAT)}


def row_narrow(i, rng):
    return {"txn_id": f"TXN{i:08d}", "amount": round(rng.uniform(1, 25000), 2),
            "currency": rng.choice(CUR), "status": rng.choice(STAT)}


def row_wide(i, rng):
    r = row_uniform(i, rng)
    r.update({"balance_after": round(rng.uniform(0, 200000), 2), "fee": round(rng.uniform(0, 50), 2),
              "fx_rate": round(rng.uniform(0.2, 4.0), 4), "fx_pair": rng.choice(["AEDUSD", "AEDEUR", "AEDGBP", "AEDSAR"]),
              "device_id": f"DV{rng.randint(10**5, 10**6 - 1)}", "ip_country": rng.choice(["AE", "SA", "GB", "US", "IN"]),
              "merchant_id": f"M{rng.randint(10**6, 10**7 - 1)}", "category": rng.choice(CAT),
              "branch": f"BR{rng.randint(1, 120):03d}", "auth_code": f"{rng.randint(100000, 999999)}",
              "rrn": f"{rng.randint(10**11, 10**12 - 1)}", "terminal_id": f"T{rng.randint(10**4, 10**5 - 1)}",
              "card_last4": f"{rng.randint(0, 9999):04d}", "is_recurring": rng.choice([True, False]),
              "risk_score": rng.randint(0, 100)})
    return r


def row_semi(i, rng):
    r = {"txn_id": f"TXN{i:08d}", "amount": round(rng.uniform(1, 25000), 2), "currency": rng.choice(CUR),
         "direction": rng.choice(DIRN), "counterparty": rng.choice(MERCH), "channel": rng.choice(CHAN),
         "status": rng.choice(STAT), "posted_at": dt(rng)}
    opt = {"note": "auto-categorized", "fx_rate": round(rng.uniform(0.2, 4), 4),
           "fee": round(rng.uniform(0, 50), 2), "memo": rng.choice(["gift", "salary", "refund", "bill"])}
    for k, v in opt.items():
        if rng.random() < 0.4:
            r[k] = v
    return r


def row_nested(i, rng):
    return {"txn_id": f"TXN{i:08d}", "amount": round(rng.uniform(1, 25000), 2),
            "currency": rng.choice(CUR), "status": rng.choice(STAT),
            "counterparty": {"name": rng.choice(MERCH), "mcc": f"{rng.randint(1000, 9999)}", "country": rng.choice(["AE", "SA", "GB"])},
            "geo": {"city": rng.choice(CITY), "lat": round(rng.uniform(24, 26), 5), "lon": round(rng.uniform(54, 56), 5)},
            "splits": [{"category": rng.choice(CAT), "amount": round(rng.uniform(1, 500), 2)} for _ in range(rng.randint(1, 3))]}


SHAPES = {"uniform_flat": (row_uniform, True), "narrow": (row_narrow, True), "wide": (row_wide, True),
          "semi_uniform": (row_semi, False), "nested": (row_nested, False)}

datasets = []
for size in [100, 1000, 10000, 100000]:
    datasets.append((f"uniform_flat_n{size}", "uniform_flat", size, size == 10000))
for shape in ["narrow", "wide", "semi_uniform", "nested"]:
    datasets.append((f"{shape}_n10000", shape, 10000, True))

manifest = []
for did, shape, size, do_yaml in datasets:
    gen, flat = SHAPES[shape]
    rng = random.Random(hash((shape, size)) & 0xFFFFFFFF)
    rows = [gen(i, rng) for i in range(size)]
    data = {"transactions": rows}
    (DATA / f"{did}.json").write_text(json.dumps(data, ensure_ascii=False))
    (OUT / f"{did}__json_compact.txt").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
    (OUT / f"{did}__json_pretty.txt").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    if flat:
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
        (OUT / f"{did}__csv.txt").write_text(buf.getvalue())
    if do_yaml and HAVE_YAML:
        (OUT / f"{did}__yaml.txt").write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    manifest.append({"id": did, "shape": shape, "size": size, "flat": flat, "yaml": bool(do_yaml and HAVE_YAML)})
    print(f"gen {did} ({shape}, n={size})")

(DATA / "manifest.json").write_text(json.dumps(manifest, indent=2))
print("MANIFEST", len(manifest), "datasets ; yaml=", HAVE_YAML)
