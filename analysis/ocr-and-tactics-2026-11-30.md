# OCR audit, corrected tactics, and the three routes compared
**30 Nov 2026 · all figures recomputed from `analysis/images/*.json` (n = 2,012 distinct boards, 1985–2025) · no number below is carried over from the 50-board pilot**

## 1. OCR: the failure is structural, not a handful of bad boards

| | |
|---|---|
| boards with OCR text | 1,758 / 2,012 (87.4 %) |
| boards with zero OCR characters | **254 (12.6 %)** |
| boards where layout (route A) says ≥10 % of the board is text, but OCR recovered **<25 %** of that area | **836 of 1,693 (49.4 %)** — measured as OCR text-area coverage below 25 % of route A's text area |

By board regime and decade:

| regime | decade | n | OCR zero | OCR recovered <25 % of text area | median chars | median text area (A) |
|---|---|---|---|---|---|---|
| advertisement board | 1990s | 769 | 96 (12.5 %) | 48 % | 118 | 0.21 |
| entry board | 2000s | 713 | 141 (19.8 %) | **69 %** | 35 | 0.19 |
| case board | 2010s | 328 | 9 (2.7 %) | 36 % | 786 | 0.39 |
| case board | 2020s | 198 | 6 (3.0 %) | 19 % | 1,046 | 0.37 |

**The boards do carry text; the reader is losing it.** On **196 boards** OCR returned nothing while the nine-reading majority says the board has text, and on **56** of them three models agree on the headline string itself (e.g. `#123`, 1992: *“ISN'T IT AWFUL WHEN YOU SPEND A LOT OF MONEY AND NO ONE NOTICES!”* — OCR: 0 characters, 0 blocks, route A text area 0.11).

**Cause, in order of size:** (1) macOS Vision run on photographs of printed boards and on highly stylised display type; (2) zh-Hant mixed with Latin at small point sizes (credits, body copy); (3) 2000s entry boards are photos of print ads with dense small credit blocks — hence the 69 % failure rate, the worst of any era. Upscaling to 2,000 px fixed resolution; it did not fix stylisation.

**Consequence:** `patterns.json → copy_length_by_regime` cannot be used as a trend. Its 1990s median (118 chars) and 2000s median (35 chars) are mostly OCR loss. Restricting to OCR-reliable boards lifts those medians to 319 and 161 chars — a 3–5× swing produced by the reliability filter alone. That filter keeps only text-dense boards, so it is selection bias, not design. **Do not quote a character-count trend in the column.**

## 2. The repair that was possible without re-running OCR

A per-board verbal layer, three tiers, in `analysis/verbal-layer-2026-11-30.csv`:

| tier | rule | boards |
|---|---|---|
| `agree3` | 3/3 models agree on the headline string (Jaccard ≥ 0.8) | 578 |
| `partial` | 2/3 agree, or one clean transcription | 1,401 |
| `none` | no model returned a headline | 33 |

1,979 of 2,012 boards now have a defensible headline string; 578 are verbatim-grade.

**What that buys — a claim that survives:** headline length is **flat across four decades**: 27.5 chars (1990s ads, n=180) · 21 (2000s, n=155) · 23 (2010s, n=147) · 25.5 (2020s, n=94). The line on the board never got longer. What changed is the board around it. That is the column's sentence, and it is measured, not read.

**What it does not buy:** body-copy length (the reliable subset covers only 25–35 % of boards and is biased); and Chinese *share*. Headline transcription is 160/180 Latin in the 1990s and 94/94 Latin in the 2020s, while OCR finds Chinese characters on 40 % (1990s), 78 % (2000s), 55 % (2010s), 75 % (2020s) of *readable* boards — so the form is an English headline over a Chinese body, which is an observation, not a percentage.

## 3. Tactic re-test on the full set (consensus of 9 readings, with controls)

| tactic | full set | verdict |
|---|---|---|
| **Irony vs complement** | irony 31.7 % (1990s) → 29.7 % (2000s) → 14.6 % (2010s) → 5.6 % (2020s); complement 54 → 63 → 84 → 92 % | **No rise — the opposite.** Within Print/Press/Poster only: irony 46 → 40 → 31 → 33 %. Two controls (regime, medium) agree. **The pilot's “9/17 irony in 2010s–20s” is a single-model artefact**: on the same 2,012 boards, gpt-4o-mini under prompt v1 labels 51.9 % of boards ironic; gemini under v2 labels 2.4 %. The span across nine readers is **2.4 %–51.9 %**. Irony is a reading, not a rate. |
| **Direct address** | print: 10 % in both the 1990s and 2000s; case boards: 6.7 % (2010s) → **28.3 % (2020s)**, z = −6.75, p < 0.001 | **Survives.** Consistent inside Design & Craft (5 → 27 %), Digital (12 → 26 %), Media (9 → 44 %), Special (18 → 41 %). Qualified: these are case boards, so it is the campaign photograph, not the ad, that looks back. |
| **The object as hero** | object 21 % (1990s ads) → 11 % (2000s) → 22 % (2010s) → 16 % (2020s) | **Does not survive the pilot's wording.** Object share falls first, then recovers; no monotone trend. Photograph dominates every period (48–63 %). |
| **All-type boards** | pure type 15 % (1990s ads) → 7 % (2000s) → 2.7 % (2010s) → 0.5 % (2020s) | **Survives as a disappearance** — but single-source (route C only), and route A's text-area does not separate pure-type from photographic boards, so it is not corroborated by geometry. Report it as “a 1990s print form that ends”, not as a number. |
| **Medal effect** | irony by medal, 1990s ads: Gold 28.3 % (n=106) · Silver 31.0 % (n=248) · Bronze 32.2 % (n=382) · Best 43.5 % (n=23) | **Nothing.** Differences are inside sampling error; the “Best” cell is 23 boards. |

## 4. The three routes, on the same 2,012 pictures

| | A · layout | B · OCR | C · vision panel |
|---|---|---|---|
| coverage | 2,012 / 2,012 | 1,758 non-empty, ~52 % reliable | 18,045 calls, 17,920 ok (99.3 %) |
| what it measures | geometry, text-area share, density | characters, positions, language | subject, figure, gaze, division, tone |
| measured reliability | deterministic; corr with OCR chars r = 0.48; **found 115 boards where text exists but OCR = 0** | headline captured on 78 % of boards where models agree; fails on 46 % of text-bearing boards overall | 5/9 consensus: subject 93 %, gaze 95 %, division 88 %, tone 87 %, **figure 68 %**; cross-model same-prompt all-three agreement: subject 51 %, figure **26 %**, gaze 65 %, division 32 %, tone 43 % |
| what it can carry in print | density and the three board regimes; the honest text-presence baseline | verbatim quotes for 6–8 exemplars; the flat-headline result when joined to C | “who is in the picture”, “does anyone look at us”; nothing about figure or irony rates |
| what it cannot | read anything | length, language share, anything across eras | separate its own prior from the board |

They audit each other, and that is the useful product: **196 boards where OCR failed but every model saw text; 90 where every model said “no text” but OCR read ≥50 characters.** Neither route alone is evidence.

**Which reader to keep:** `gpt-4o-mini | v2_grammar` is the only configuration whose text judgements are trustworthy — 2.2 % “no text” calls on boards with ≥50 OCR characters, 97 % headline field completion. `v3_blind` must be dropped for text fields: it calls 47.9 % of the collection “no text” and 55.4 % of text-bearing boards “no text”. In the other direction, gemini under `v3_blind` hallucinates text — it calls only 12 % of zero-OCR boards “no text”.

## 5. For the column: keep / drop

**Keep (measured):** the three board regimes (`text_area` 0.21 / 0.19 / 0.37); flat headline length 21–28 characters across four decades; all-type boards disappear; direct address rises to 28 % in the 2020s case boards; English headline over a Chinese body.

**Drop (not measurable or refuted):** “ads got 40× wordier”; “irony overtakes complement”; “the object is the hero and survives into the 2020s”; any medal effect; any Chinese-share percentage.

## Files
- `analysis/ocr-audit-2026-11-30.json` — every count in §1–§3, machine-readable
- `analysis/verbal-layer-2026-11-30.csv` — one row per board: regime, text_area, OCR chars and reliability flag, headline + tier + length + language, consensus labels with confidence
