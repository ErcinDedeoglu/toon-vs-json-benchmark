"""Generate a 100k-row uniform banking dataset and count JSON tokens.

Headline benchmark: the -34% (TOON vs compact JSON) figure. Synthetic data,
seeded for reproducibility. Writes intermediates into ../data/.
"""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

try:
    import tiktoken
except ImportError:
    raise SystemExit("pip install tiktoken")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

random.seed(42)
N = 100_000
base = datetime(2026, 1, 1)
currencies = ["AED", "USD", "EUR", "GBP", "SAR"]
directions = ["debit", "credit"]
statuses = ["settled", "pending", "reversed"]
channels = ["card", "transfer", "direct_debit", "atm", "wallet"]
merchants = ["Carrefour UAE", "DEWA", "Emirates NBD", "Noon", "Talabat",
             "Etisalat", "ADNOC", "Amazon AE", "Dubai Taxi", "Salik"]

rows = []
for i in range(N):
    dt = base + timedelta(seconds=random.randint(0, 60 * 60 * 24 * 180))
    rows.append({
        "txn_id": f"TXN{i:08d}",
        "account_id": f"AE{random.randint(10**13, 10**14 - 1)}",
        "posted_at": dt.isoformat() + "Z",
        "amount": round(random.uniform(1.0, 25000.0), 2),
        "currency": random.choice(currencies),
        "direction": random.choice(directions),
        "mcc": f"{random.randint(1000, 9999)}",
        "counterparty": random.choice(merchants),
        "channel": random.choice(channels),
        "status": random.choice(statuses),
    })

data = {"transactions": rows}
json_compact = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
json_pretty = json.dumps(data, indent=2, ensure_ascii=False)

(DATA / "data.json").write_text(json.dumps(data, ensure_ascii=False))
(DATA / "json_compact.txt").write_text(json_compact)
(DATA / "json_pretty.txt").write_text(json_pretty)

enc_o = tiktoken.get_encoding("o200k_base")
enc_c = tiktoken.get_encoding("cl100k_base")

res = {
    "rows": N,
    "fields_per_row": len(rows[0]),
    "field_names": list(rows[0].keys()),
    "json_compact_chars": len(json_compact),
    "json_pretty_chars": len(json_pretty),
    "json_compact_tokens_o200k": len(enc_o.encode(json_compact)),
    "json_pretty_tokens_o200k": len(enc_o.encode(json_pretty)),
    "json_compact_tokens_cl100k": len(enc_c.encode(json_compact)),
}
(DATA / "json_tokens.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
print("-> wrote data/{data.json, json_compact.txt, json_pretty.txt, json_tokens.json}")
