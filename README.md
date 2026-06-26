# TOON vs JSON — Token Benchmark

**How many tokens does [TOON](https://github.com/toon-format/toon) actually save versus JSON?** I measured it on realistic, synthetic banking data — across **5 tokenizers** and **5 data shapes** — instead of trusting the headline number.

Companion code for the article **[TOON vs JSON at Banking Scale: A 100k-Row Sovereign GenAI Benchmark](https://ercin.hashnode.dev/toon-vs-json-banking-benchmark)** by [Ercin Dedeoglu](https://ercin.info), AI Architect (sovereign & regulated-banking GenAI, Dubai).

> Synthetic data only — no real customer records. Every number below is reproducible from the scripts in this repo.

## Headline result

100,000 uniform banking transactions (10 flat fields), official `@toon-format/toon` v2.3.0, OpenAI `tiktoken` `o200k_base`:

| Encoding | Prompt tokens | vs compact JSON |
|---|---|---|
| JSON, indented (2-space) | 10,712,266 | +46.5% |
| JSON, compact (minified) | 7,312,262 | baseline |
| **TOON** | **4,827,056** | **−34.0%** |

**−34.0%** vs compact JSON (−33.6% on `cl100k_base`), **−54.9%** vs indented JSON. ~2.49M tokens saved on a single 100k-row pull.

## It is not one number: 5 tokenizers

Same 10,000-row ledger, TOON vs compact JSON:

| Tokenizer | TOON saving |
|---|---|
| GPT-4o / 4.1 (o200k) | −34.0% |
| Llama-3 | −33.7% |
| GPT-4 / 3.5 (cl100k) | −33.6% |
| DeepSeek | −28.7% |
| Qwen 2.5 | −24.7% |

![TOON saving by tokenizer](charts/tokenizers.png)

The saving is real everywhere but **tokenizer-dependent**. Report the number for the model you actually serve, not just the OpenAI one.

## Where TOON wins — and where it loses

Token change vs compact JSON by data shape (10,000 rows, `o200k`):

| Shape | Change vs compact JSON |
|---|---|
| Wide tabular (25 fields) | −41.4% |
| Uniform (10 fields) | −34.0% |
| Narrow (4 fields) | −33.9% |
| Semi-uniform (varied keys) | **+17.4% (larger)** |
| Nested (objects + arrays) | **+14.2% (larger)** |

![Where TOON wins and loses](charts/shapes.png)

TOON is a tabular trick. It wins big on uniform rows and **loses to compact JSON on nested or semi-uniform data**.

## Format ranking (uniform data)

| Format | Tokens (10k rows) |
|---|---|
| CSV | 473,964 |
| **TOON** | **482,782** |
| JSON compact | 731,345 |
| YAML | 844,590 |
| JSON pretty | 1,071,349 |

![Format efficiency ranking](charts/formats.png)

CSV is ~2% leaner; TOON's small premium buys an explicit row count, a typed field header, and a lossless round-trip back to JSON (including nested fields CSV can't hold).

## Reproduce

```bash
pip install -r requirements.txt
npm install            # @toon-format/toon

# Headline: 100k uniform rows -> -34%
python headline/gen_dataset.py
node   headline/encode.mjs
python headline/tokenize_toon.py      # -> results/headline.results.json

# Extended: 5 tokenizers x 5 shapes x scaling curve
python extended/bench_gen.py
node   extended/bench_encode.mjs
python extended/bench_tok.py          # -> results/extended.results.json + extended.derived.json
python extended/make_charts.py        # -> charts/*.svg
```

Pre-computed outputs live in [`results/`](results/).

## Method & honesty notes

- **Measured, not borrowed.** Token counts come from real tokenizers: `tiktoken` (`o200k_base`, `cl100k_base`) and HuggingFace `transformers` for Llama-3, DeepSeek, and Qwen 2.5.
- **Baseline matters.** The widely-quoted "40–60%" TOON saving is measured against *pretty* JSON. This repo reports against *compact* (minified) JSON, the harder and more honest baseline. Against pretty JSON the figures are larger (e.g. −54.9% on the uniform set).
- **Accuracy is not measured here.** This is a token-count benchmark. For task accuracy, see the [TOON repo benchmarks](https://github.com/toon-format/toon) and independent tests.
- **TOON is an input format.** Use it for what the model reads; keep JSON for what it writes ([arXiv:2603.03306](https://arxiv.org/abs/2603.03306) finds JSON generation more reliable).
- Data is synthetic and seeded, so results are reproducible.

## License

MIT © 2026 Ercin Dedeoglu — [ercin.info](https://ercin.info)
