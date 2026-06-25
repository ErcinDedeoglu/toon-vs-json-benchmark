"""Tokenize every format x dataset across 5 tokenizers. -> results/extended.{results,derived}.json

tiktoken runs on all sizes; HuggingFace tokenizers (Llama-3, DeepSeek, Qwen) run up to
10k rows only, to keep runtime reasonable.
"""
import glob
import json
import os
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out_ext"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
manifest = {m["id"]: m for m in json.loads((ROOT / "data_ext" / "manifest.json").read_text())}

import tiktoken
enc_o = tiktoken.get_encoding("o200k_base")
enc_c = tiktoken.get_encoding("cl100k_base")

tokenizers = {
    "gpt-4o (o200k)": ("tiktoken", lambda t: len(enc_o.encode(t, disallowed_special=()))),
    "gpt-4 (cl100k)": ("tiktoken", lambda t: len(enc_c.encode(t, disallowed_special=()))),
}

HF = {"qwen2.5": "Qwen/Qwen2.5-0.5B", "deepseek": "deepseek-ai/deepseek-llm-7b-base",
      "llama3": "NousResearch/Meta-Llama-3-8B"}
try:
    from transformers import AutoTokenizer
    for name, repo in HF.items():
        try:
            tk = AutoTokenizer.from_pretrained(repo, use_fast=True, trust_remote_code=False)
            tokenizers[name] = ("hf", (lambda tok: (lambda t: len(tok.encode(t, add_special_tokens=False))))(tk))
            print("loaded HF", name)
        except Exception as e:
            print("skip HF", name, repr(e)[:80])
except Exception as e:
    print("no transformers:", repr(e)[:80])

results = []
for path in sorted(glob.glob(str(OUT / "*.txt"))):
    did, fmt = os.path.basename(path)[:-4].split("__", 1)
    m = manifest[did]
    text = Path(path).read_text()
    for tname, (kind, fn) in tokenizers.items():
        if kind == "hf" and m["size"] > 10000:
            continue
        results.append({"dataset": did, "shape": m["shape"], "size": m["size"],
                        "format": fmt, "tokenizer": tname, "tokens": fn(text), "chars": len(text)})
    print("tok", did, fmt)

(RESULTS / "extended.results.json").write_text(json.dumps(results, indent=2))


def find(ds, fmt, tok):
    for r in results:
        if r["dataset"] == ds and r["format"] == fmt and r["tokenizer"] == tok:
            return r["tokens"]
    return None


def pct(b, n):
    return round((b - n) / b * 100, 1) if b else None


toks = sorted({r["tokenizer"] for r in results})
curve = []
for size in [100, 1000, 10000, 100000]:
    ds = f"uniform_flat_n{size}"
    for tk in toks:
        jc, jp, tn = find(ds, "json_compact", tk), find(ds, "json_pretty", tk), find(ds, "toon", tk)
        if jc and tn:
            curve.append({"size": size, "tokenizer": tk, "json_compact": jc, "json_pretty": jp,
                          "toon": tn, "sav_vs_compact_pct": pct(jc, tn), "sav_vs_pretty_pct": pct(jp, tn)})
shapes = []
for shape in ["narrow", "uniform_flat", "wide", "semi_uniform", "nested"]:
    ds = f"{shape}_n10000"
    row = {"shape": shape}
    for fmt in ["json_compact", "json_pretty", "toon", "csv", "yaml"]:
        row[fmt] = find(ds, fmt, "gpt-4o (o200k)")
    if row["json_compact"] and row["toon"]:
        row["sav_vs_compact_pct"] = pct(row["json_compact"], row["toon"])
        row["sav_vs_pretty_pct"] = pct(row["json_pretty"], row["toon"]) if row["json_pretty"] else None
    shapes.append(row)
tokcmp = []
for tk in toks:
    jc, tn = find("uniform_flat_n10000", "json_compact", tk), find("uniform_flat_n10000", "toon", tk)
    if jc and tn:
        tokcmp.append({"tokenizer": tk, "json_compact": jc, "toon": tn, "sav_vs_compact_pct": pct(jc, tn)})

derived = {"curve": curve, "shapes": shapes, "tokenizer_compare": tokcmp, "tokenizers": toks}
(RESULTS / "extended.derived.json").write_text(json.dumps(derived, indent=2))
print(json.dumps(derived, indent=2))
print("-> wrote results/extended.results.json + extended.derived.json")
