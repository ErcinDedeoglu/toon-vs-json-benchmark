"""Render the result charts as SVG into ../charts/ from results/extended.derived.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
D = json.loads((ROOT / "results" / "extended.derived.json").read_text())

BG, CARD, CARD2 = "#0f1d3a", "#14264a", "#1b3158"
STROKE, STROKE2 = "#2c4470", "#38598f"
LIGHT, MUT, AXIS = "#eef2fb", "#9fb0d0", "#6f86b0"
GOLD, GOLD2, ALERT = "#ffcc5a", "#e8b94a", "#e07a5f"
HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 720" width="1200" height="720" '
        'font-family="Inter, system-ui, sans-serif">\n')


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def header(title, subtitle, pill):
    s = f'<rect width="1200" height="720" fill="{BG}"/>\n'
    s += f'<text x="48" y="60" font-size="33" font-weight="700" fill="{LIGHT}">{esc(title)}</text>\n'
    s += f'<text x="48" y="90" font-size="16" fill="{MUT}">{esc(subtitle)}</text>\n'
    if pill:
        w = 28 + len(pill) * 9
        s += (f'<rect x="{1152-w}" y="38" width="{w}" height="34" rx="8" fill="{GOLD2}"/>'
              f'<text x="{1152-w/2:.0f}" y="60" text-anchor="middle" font-size="12" font-weight="700" fill="#0f1d3a">{esc(pill)}</text>\n')
    return s


def footer():
    return (f'<text x="1152" y="688" text-anchor="end" font-size="13" font-weight="600" '
            f'fill="{GOLD2}">© 2026 Ercin Dedeoglu · AI Architect</text>\n')


def write(name, body):
    (CHARTS / name).write_text(HEAD + body + "</svg>\n")
    print("wrote charts/" + name)


def T(x, y, size, text, fill=LIGHT, w=700, a="start", mono=False):
    f = 'font-family="JetBrains Mono, monospace"' if mono else ""
    an = f' text-anchor="{a}"' if a != "start" else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}"{an} {f}>{esc(text)}</text>\n'


def tokenizers():
    rows = sorted(D["tokenizer_compare"], key=lambda r: -r["sav_vs_compact_pct"])
    nice = {"gpt-4o (o200k)": "GPT-4o / 4.1 (o200k)", "gpt-4 (cl100k)": "GPT-4 / 3.5 (cl100k)",
            "llama3": "Llama-3", "deepseek": "DeepSeek", "qwen2.5": "Qwen 2.5"}
    b = header("The saving is tokenizer-dependent", "TOON vs compact JSON · 10,000 uniform rows", "")
    x0, mw, mp = 430, 560, 40.0
    y = 200
    for r in rows:
        v = r["sav_vs_compact_pct"]
        b += f'<rect x="{x0}" y="{y}" width="{mw*v/mp:.0f}" height="46" rx="7" fill="{GOLD2}" stroke="{GOLD}"/>\n'
        b += T(48, y + 30, 18, nice[r["tokenizer"]])
        b += T(x0 + mw * v / mp + 12, y + 30, 20, f"-{v}%", GOLD, mono=True)
        y += 70
    b += footer()
    write("tokenizers.svg", b)


def shapes():
    order = ["wide", "uniform_flat", "narrow", "semi_uniform", "nested"]
    lab = {"wide": "Wide (25 fields)", "uniform_flat": "Uniform (10 fields)", "narrow": "Narrow (4 fields)",
           "semi_uniform": "Semi-uniform", "nested": "Nested"}
    rm = {r["shape"]: r for r in D["shapes"]}
    b = header("Where TOON wins and loses", "Token change vs compact JSON by shape · 10,000 rows · o200k", "")
    cx, sc = 660, 9.0
    b += f'<line x1="{cx}" y1="160" x2="{cx}" y2="540" stroke="{MUT}" stroke-width="2"/>\n'
    b += T(cx, 150, 12, "compact JSON = 0", MUT, a="middle", mono=True)
    y = 190
    for sh in order:
        chg = round((rm[sh]["toon"] - rm[sh]["json_compact"]) / rm[sh]["json_compact"] * 100, 1)
        w = sc * abs(chg)
        if chg < 0:
            b += f'<rect x="{cx-w:.0f}" y="{y}" width="{w:.0f}" height="44" rx="7" fill="{GOLD2}" stroke="{GOLD}"/>\n'
            b += T(cx - w - 12, y + 28, 18, f"-{abs(chg)}%", GOLD, a="end", mono=True)
        else:
            b += f'<rect x="{cx}" y="{y}" width="{w:.0f}" height="44" rx="7" fill="{ALERT}"/>\n'
            b += T(cx + w + 12, y + 28, 18, f"+{chg}%", ALERT, mono=True)
        b += T(48, y + 28, 16, lab[sh])
        y += 66
    b += footer()
    write("shapes.svg", b)


def formats():
    u = next(r for r in D["shapes"] if r["shape"] == "uniform_flat")
    data = [("CSV", u["csv"], GOLD2), ("TOON", u["toon"], GOLD), ("JSON compact", u["json_compact"], CARD2),
            ("YAML", u["yaml"], CARD2), ("JSON pretty", u["json_pretty"], CARD2)]
    data = [d for d in data if d[1]]
    data.sort(key=lambda d: d[1])
    b = header("TOON sits between CSV and JSON", "Tokens for 10,000 uniform rows · o200k", "")
    x0, mw, mx = 330, 620, max(d[1] for d in data)
    y = 190
    for name, val, fill in data:
        b += f'<rect x="{x0}" y="{y}" width="{mw*val/mx:.0f}" height="48" rx="7" fill="{fill}" stroke="{GOLD if fill==GOLD else STROKE2}"/>\n'
        b += T(48, y + 31, 17, name, GOLD if name == "TOON" else LIGHT)
        b += T(x0 + mw * val / mx + 12, y + 31, 18, f"{val:,}", LIGHT, mono=True)
        y += 66
    b += footer()
    write("formats.svg", b)


def scaling():
    o = sorted([c for c in D["curve"] if c["tokenizer"] == "gpt-4o (o200k)"], key=lambda c: c["size"])
    sizes = [c["size"] for c in o]
    comp = [c["sav_vs_compact_pct"] for c in o]
    pret = [c["sav_vs_pretty_pct"] for c in o]
    b = header("The saving holds from 100 to 100,000 rows", "TOON saving by payload size · o200k", "")
    px0, px1, py0, py1, ymax = 180, 1120, 480, 180, 70

    def X(i):
        return px0 + (px1 - px0) * i / (len(sizes) - 1)

    def Y(v):
        return py0 + (py1 - py0) * v / ymax

    for g in range(0, ymax + 1, 10):
        b += f'<line x1="{px0}" y1="{Y(g):.0f}" x2="{px1}" y2="{Y(g):.0f}" stroke="{STROKE}" stroke-dasharray="3 4"/>\n'
        b += T(px0 - 12, Y(g) + 4, 11, f"{g}%", AXIS, a="end", mono=True)
    for i, s in enumerate(sizes):
        b += T(X(i), 510, 12, f"{s:,}", MUT, a="middle", mono=True)
    for vals, col, lab in [(pret, "#5b8bd0", "vs pretty"), (comp, GOLD, "vs compact")]:
        b += f'<polyline points="{" ".join(f"{X(i):.0f},{Y(v):.0f}" for i, v in enumerate(vals))}" fill="none" stroke="{col}" stroke-width="3.5"/>\n'
        for i, v in enumerate(vals):
            b += f'<circle cx="{X(i):.0f}" cy="{Y(v):.0f}" r="6" fill="{col}"/>\n'
        b += T(X(len(vals) - 1), Y(vals[-1]) - 16, 14, f"{lab} {vals[-1]}%", col, a="end", mono=True)
    b += footer()
    write("scaling.svg", b)


tokenizers()
shapes()
formats()
scaling()
print("ALL CHARTS DONE")
