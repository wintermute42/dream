# Claude models for live visual directions

A small, reproducible comparison: which Claude model and which prompt write good *visual directions* for Dream live,
how fast, and at what cost. Measured 2026-12-02 with `scripts/llm_bench.py` from a Mac on a home internet line.

## What was asked

Every 15 seconds (one musical phrase: 8 bars at 128 BPM) a model gets the moment of a show as JSON – the scene in
words, the music (tempo, energy 0–1, trend, section, mood), how much the performers move and what is shown now – and
answers one JSON object Dream could apply at once (structured outputs, fixed schema):

`prompt` (8–30 words for SD-Turbo), `calm` / `wild` (3–6 words each), `world` (style world), `fx` and `fx_amt`,
`strength`, `zoom`, `rot`, `hue`, `drift`, `beat_snap`, `hold_bars`.

Five invented, typical moments: ambient opening, techno peak with a fire performer, piano breakdown with a dancer,
psytrance build with LED poi, late jazzy lounge. Two system prompts: **short** (one paragraph) and **guide** (every
field explained, rules for energy, one example). Six configurations (Haiku 5.5, Sonnet 5.5, Opus 5.5, each at effort
`low` and `medium`, adaptive thinking), 3 rounds: 180 calls, streamed, with prompt caching on.

## How it was rated

- **Valid / Checks** (no model): valid JSON; numbers in Dream's ranges; prompt and calm/wild word counts within the
  limits; prompt not a near-copy of what is shown or of the last two prompts. *Checks* is the share of these passed.
- **Quality 1–5**: a judge model (Opus 5.5, effort high) rates every answer blind – per moment and round all answers
  shuffled under anonymous ids – on *fit* (scene, mood, energy, trend, section), *imagery* (concrete, paintable by a
  small fast model, calm/wild words that belong to the picture) and *control* (world, effect and numbers sensible for
  the energy, a thread with what is shown now). 1 unusable, 2 weak, 3 usable, 4 good, 5 excellent; the column is the
  mean of the three.
- **Variety**: 1 − mean word overlap (Jaccard) of the prompts the same configuration wrote for the same moment across
  rounds; higher means less repetition.
- **Latency**: time to the first answer token (TTFT) and to the end of the answer, median and 90th percentile.
- **Cost**: from each response's `usage` at the list prices of 2026-12-02 (input, output incl. thinking, cache reads and
  writes); per live minute = 4 calls.

## Results

n = 15 per row (5 moments × 3 rounds). All 180 calls succeeded, all answers were valid JSON. The whole comparison cost
1.46 USD (0.88 for the answers, the rest for the judge).

| Model · effort | Prompt | Checks | Quality 1–5 | Variety | TTFT median / p90 (s) | Total median / p90 (s) | USD per live hour |
|---|---|---|---|---|---|---|---|
| Haiku 5.5 · low | guide | 92% | 4.02 | 0.40 | 1.18 / 2.17 | 2.14 / 3.05 | 0.07 |
| Haiku 5.5 · low | short | 92% | 3.51 | 0.46 | 1.22 / 2.08 | 2.02 / 2.94 | 0.05 |
| Haiku 5.5 · medium | guide | 90% | 3.64 | 0.42 | 1.16 / 1.51 | 1.97 / 2.94 | 0.06 |
| Haiku 5.5 · medium | short | 90% | 3.33 | 0.52 | 1.03 / 3.03 | 2.09 / 3.55 | 0.05 |
| Sonnet 5.5 · low | guide | 88% | 4.33 | 0.39 | 1.41 / 1.56 | 2.68 / 2.89 | 1.48 |
| Sonnet 5.5 · low | short | 98% | 3.89 | 0.60 | 1.39 / 1.58 | 2.73 / 2.88 | 1.10 |
| Sonnet 5.5 · medium | guide | 87% | 4.33 | 0.34 | 1.43 / 1.54 | 2.57 / 2.93 | 1.17 |
| Sonnet 5.5 · medium | short | 98% | 3.91 | 0.63 | 1.37 / 1.55 | 2.66 / 2.85 | 0.90 |
| Opus 5.5 · low | guide | 97% | 4.31 | 0.59 | 1.45 / 1.58 | 3.03 / 3.27 | 2.92 |
| Opus 5.5 · low | short | 100% | 3.91 | 0.79 | 1.48 / 1.69 | 3.17 / 3.62 | 2.20 |
| Opus 5.5 · medium | guide | 95% | 4.29 | 0.57 | 1.49 / 1.66 | 3.09 / 3.36 | 2.29 |
| Opus 5.5 · medium | short | 100% | 3.80 | 0.81 | 1.49 / 1.60 | 3.22 / 3.44 | 1.81 |

## Recommendation

| Purpose | Model | Why |
|---|---|---|
| Live direction every phrase (default) | **Haiku 5.5, effort low, guide prompt** | Good (4.0), complete answer in about 2 s, about 0.07 USD per live hour – 15–40× cheaper than the others. |
| Live, best quality | **Sonnet 5.5, effort low, guide prompt** | Highest rating (4.33) at about 1.1–1.5 USD per hour; Opus is no better live and costs about twice as much. |
| Planning before a show, playlists, new worlds (offline) | **Opus 5.5, effort low** | As good as Sonnet, clearly the most varied and the most reliable on the checks; latency and price matter less offline. |

- The **guide prompt** is worth it everywhere (+0.4 to +0.5); it costs a few hundred input tokens more per call.
- **Effort medium** brings nothing for this task (Haiku even rates lower); use `low`.
- Every configuration answers well within a phrase (all p90 below 3.7 s), so latency does not decide the choice.
- A cloud model needs a network at the venue: keep a local fallback (Ollama or fixed rules) for when it is gone.

## Limits

- Small sample (15 answers per row): differences below about 0.3 points are within the noise.
- The judge is an Opus model and may prefer answers that read like its own; the scores were not checked against human
  ratings yet.
- Latency was measured from one place on one day; it depends on the line and the API's load.
- The local model Dream uses today (`llama3.2:3b` via Ollama) was not part of this run.

## Run it again

```
ant auth login                                            # or DREAM_ANTHROPIC_API_KEY in dream.env
uv run --with anthropic python scripts/llm_bench.py --plan   # matrix and worst case, no call
uv run --with anthropic python scripts/llm_bench.py          # 180 calls + judge, stops before --budget (30 USD)
```

Options: `--runs`, `--configs haiku-low,sonnet-low`, `--scenes`, `--prompts`, `--no-judge`, `--budget`,
`--report <run>`. Results, the table and a ledger of every call's cost go to `~/.local/state/dream/llm-bench/`; the
ledger counts all runs together, so the budget holds across runs. The prices in the script are those of 2026-12-02 –
check them before relying on the cost columns.
