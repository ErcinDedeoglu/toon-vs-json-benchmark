"""Tokenize the TOON output and compute savings vs JSON. -> results/headline.results.json"""
import json
from pathlib import Path

import tiktoken

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

toon = (DATA / "toon.txt").read_text()
jt = json.loads((DATA / "json_tokens.json").read_text())

enc_o = tiktoken.get_encoding("o200k_base")
enc_c = tiktoken.get_encoding("cl100k_base")
toon_o = len(enc_o.encode(toon))
toon_c = len(enc_c.encode(toon))

jc_o = jt["json_compact_tokens_o200k"]
jp_o = jt["json_pretty_tokens_o200k"]
jc_c = jt["json_compact_tokens_cl100k"]


def pct(base, new):
    return round((base - new) / base * 100, 1)


res = {
    "rows": jt["rows"],
    "fields": jt["fields_per_row"],
    "toon_chars": len(toon),
    "tokens": {
        "o200k": {"json_pretty": jp_o, "json_compact": jc_o, "toon": toon_o},
        "cl100k": {"json_compact": jc_c, "toon": toon_c},
    },
    "savings_o200k_vs_compact_pct": pct(jc_o, toon_o),
    "savings_o200k_vs_pretty_pct": pct(jp_o, toon_o),
    "savings_cl100k_vs_compact_pct": pct(jc_c, toon_c),
    "tokens_per_row": {
        "toon_o200k": round(toon_o / jt["rows"], 2),
        "json_compact_o200k": round(jc_o / jt["rows"], 2),
        "json_pretty_o200k": round(jp_o / jt["rows"], 2),
    },
}
print(json.dumps(res, indent=2))
(RESULTS / "headline.results.json").write_text(json.dumps(res, indent=2))
print("-> wrote results/headline.results.json")
