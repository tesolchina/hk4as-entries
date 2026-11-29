#!/usr/bin/env python3
"""Rebuild the verbal layer + OCR audit from analysis/images/*.json.

Outputs:
  analysis/verbal-layer-2026-11-30.csv   one row per board
  analysis/ocr-audit-2026-11-30.json     every aggregate quoted in the report

Definitions:
  coverage_ratio = B.text_coverage / A.text_area   (how much of the text area OCR actually read)
  ocr_reliable   = ocr_chars>0 and text_area>0.05 and coverage_ratio>=0.5
  headline tier  = agree3 (3/3 models, Jaccard>=0.8) / partial / single / none, from C[*|v2_grammar]
"""
import csv, collections, glob, json, re, statistics

MODELS = ["gemini-2.5-flash", "qwen3-vl-235b-a22b-instruct", "gpt-4o-mini"]
PROMPTS = ["v1_schema", "v2_grammar", "v3_blind"]

def regime(y): return "advertisement board" if y < 2000 else ("entry board" if y < 2010 else "case board")
def decade(y): return f"{y//10*10}s"
def norm(s):
    s = (s or "").lower(); s = re.sub(r"[^a-z0-9\u4e00-\u9fff ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()
def words(s): return [w for w in norm(s).split() if len(w) > 1]
def jaccard(a, b):
    A, B = set(words(a)), set(words(b))
    return 0.0 if not A or not B else len(A & B) / len(A | B)
def consensus(r, field):
    vals = [r["C"].get(f"{m}|{p}", {}).get(field) for m in MODELS for p in PROMPTS]
    vals = [v for v in vals if v]
    if not vals: return None, 0.0
    top = collections.Counter(vals).most_common(1)[0]
    return top[0], top[1] / len(vals)
def ci(k, n):
    p = k / n; se = (p * (1 - p) / n) ** 0.5
    return [round(max(0, p - 1.96 * se) * 100, 1), round(min(1, p + 1.96 * se) * 100, 1)]

recs = [json.load(open(f)) for f in sorted(glob.glob("analysis/images/*.json"))]
rows = []
for r in recs:
    ta = r["A"].get("text_area", 0) or 0
    cov = r["B"].get("text_coverage", 0) or 0
    chars = r["B"].get("ocr_chars", 0) or 0
    ratio = round(cov / ta, 3) if ta > 0.02 else None
    hs = [(r["C"].get(f"{m}|v2_grammar", {}) or {}).get("headline_on_board") for m in MODELS]
    hs = [h for h in hs if h and len(norm(h)) > 2]
    if len(hs) == 3:
        tier = "agree3" if min(jaccard(hs[0], h) for h in hs[1:]) >= 0.8 else "partial"
    elif len(hs) == 2: tier = "partial"
    elif hs: tier = "single"
    else: tier = "none"
    h = hs[0] if hs else ""
    zh, la = len(re.findall(r"[\u4e00-\u9fff]", h)), len(re.findall(r"[A-Za-z]", h))
    div, dc = consensus(r, "division"); gz, gc = consensus(r, "gaze"); sj, sc = consensus(r, "subject")
    rows.append(dict(id=r["id"], year=r["year"], regime=regime(r["year"]), group=r["group"], medal=r["medal"],
        text_area=round(ta, 3), ocr_chars=chars, coverage_ratio=ratio,
        ocr_reliable=(chars > 0 and ta > 0.05 and ratio is not None and ratio >= 0.5),
        headline_tier=tier, headline=h, headline_len=len(h.strip()) if h else 0,
        headline_lang=("zh" if zh > la else ("latin" if la else "none")),
        division=div, division_conf=round(dc, 2), gaze=gz, subject=sj))

with open("analysis/verbal-layer-2026-11-30.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

out = {"generated_note": "rebuild with analysis/build_verbal_layer.py", "collection": len(rows),
       "ocr": {"nonzero": sum(1 for x in rows if x["ocr_chars"] > 0),
               "zero": sum(1 for x in rows if x["ocr_chars"] == 0),
               "zero_pct": round(100 * sum(1 for x in rows if x["ocr_chars"] == 0) / len(rows), 1)},
       "verbal_layer": dict(collections.Counter(x["headline_tier"] for x in rows)),
       "by_regime_decade": {}, "headline_len": {}, "division_by_decade": {}, "print_only_division": {},
       "ocr_reliability": {}, "cross_route_conflict": {}}
for r in rows:
    k = f"{r['regime']}|{decade(r['year'])}"
    s = out["by_regime_decade"].setdefault(k, {"n": 0, "ocr_zero": 0, "chars": [], "text_area": []})
    s["n"] += 1; s["ocr_zero"] += r["ocr_chars"] == 0
    s["chars"].append(r["ocr_chars"]); s["text_area"].append(r["text_area"])
for s in out["by_regime_decade"].values():
    s["median_chars"] = statistics.median(s["chars"]); s["median_text_area"] = round(statistics.median(s["text_area"]), 3)
    s["ocr_zero_pct"] = round(100 * s["ocr_zero"] / s["n"], 1); s.pop("chars"); s.pop("text_area")
g = collections.defaultdict(list)
for r in rows:
    if r["headline_tier"] == "agree3" and r["headline_len"]:
        g[f"{r['regime']}|{decade(r['year'])}"].append(r["headline_len"])
out["headline_len"] = {k: {"n": len(v), "median": statistics.median(v)} for k, v in g.items()}
for d in ["1980s", "1990s", "2000s", "2010s", "2020s"]:
    s = [r for r in rows if decade(r["year"]) == d]
    if not s: continue
    n = len(s); c = collections.Counter(r["division"] for r in s)
    out["division_by_decade"][d] = {"n": n, "irony_pct": round(100 * c["irony"] / n, 1),
                                    "irony_ci": ci(c["irony"], n), "complement_pct": round(100 * c["complement"] / n, 1)}
    p = [r for r in s if r["group"] == "Print / Press / Poster"]
    if p:
        pc = collections.Counter(r["division"] for r in p)
        out["print_only_division"][d] = {"n": len(p), "irony_pct": round(100 * pc["irony"] / len(p), 1),
                                         "complement_pct": round(100 * pc["complement"] / len(p), 1)}
tot = miss = 0
for r in rows:
    if r["text_area"] > 0.10:
        tot += 1; miss += r["coverage_ratio"] is not None and r["coverage_ratio"] < 0.25
out["ocr_reliability"] = {"boards_with_text_area_gt_0_10": tot, "ocr_missed_over_75pct": miss,
                          "pct": round(100 * miss / tot, 1)}
out["cross_route_conflict"] = {
    "ocr_zero_but_consensus_says_text": sum(1 for r in rows if r["ocr_chars"] == 0 and r["division"] not in (None, "no_text")),
    "ocr_text_but_consensus_says_no_text": sum(1 for r in rows if r["ocr_chars"] >= 50 and r["division"] == "no_text")}
json.dump(out, open("analysis/ocr-audit-2026-11-30.json", "w"), indent=1, ensure_ascii=False)
print("rows", len(rows), "|", out["ocr_reliability"], "|", out["cross_route_conflict"])
