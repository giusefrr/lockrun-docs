"""7703 per-cell reading, read-only, exactly the plan's sections 5-6 (docs/HURDLE_E_7703_PLAN.md at e994859):
acceptance cell = (null group, rule state) from the config; read at the three levels on the graded trials
(graded - refused for that candidate); worst strategy; exact Clopper-Pearson; classes: above = lower end of the exact
99% interval above alpha; below = upper end of the exact 95% interval below alpha; boundary otherwise."""
import json, math, sys
from pathlib import Path
sys.path.insert(0, "tools/redteam/scratch")
from h7805_analyze import cp            # noqa: E402  (7805's exact interval, reused unchanged)
from tools.redteam import hurdle_pool_v3 as V, hurdle_e as HE
from tools.redteam import launch as L

RES = Path("out/redteam/hurdle-pool-7703/results")
LV = (("0.045", 0.045), ("0.045/5", 0.009), ("0.045/20", 0.00225))
DECISION = {"u500-com-null", "u500-com-rare-null", "u50-com-rare-null", "u50-com-null"}

def tail_check(k, n, lo, hi):
    # P(X >= k | lo) = 0.025 and P(X <= k | hi) = 0.025, by direct log-space summation
    def lpmf(j, p): return math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1) + j * math.log(p) + (n - j) * math.log1p(-p)
    def cdf(kk, p): return sum(math.exp(lpmf(j, p)) for j in range(0, kk + 1))
    ok = True
    if hi < 1: ok &= abs(cdf(k, hi) - 0.025) < 1e-6
    if k > 0: ok &= abs(1 - cdf(k - 1, lo) - 0.025) < 1e-6
    return ok

def merged(g):
    rows = [json.loads(x) for x in (RES / f"{g}.jsonl").read_text().splitlines()]
    return V.merge(rows)        # the frozen task's own merge

def cls(k, m, a):
    lo, hi = cp(k, m)
    return "above" if cp(k, m, 0.99)[0] > a else "below" if hi < a else "boundary"

cfgs = {h: L.load_config(Path(f"tools/redteam/runs/hurdle-pool-7703-{h}.json"))[0] for h in "AB"}
acc = [(h, c) for h in "AB" for c in cfgs[h]["acceptance"]]
worlds = V.v3_worlds()
out = {"acceptance": [], "groups": {}, "tail_checks_failed": 0}
blocks = {f"{b['world']}-{b['mode']}": (h, b) for h in "AB" for b in cfgs[h]["blocks"]}
for g, (h, b) in blocks.items():
    r = merged(g)
    tv = HE.truth_vec(b["world"], worlds[b["world"]])
    G = {"half": h, "mode": b["mode"], "paths": r["n"], "viol": r["viol"], "viol_pair": r["viol_pair"],
         "premium_max": float(tv.max()), "premium_min_crashy": float(tv[tv > 0].min()) if (tv > 0).any() else 0.0,
         "assets": len(tv), "strategies": list(r["graded"]),
         "refused": {st: [sum(r["refused"][s][f"rule:{st}"] for s in r["graded"]), sum(r["graded"].values())] for st in V.STATES},
         "raised": {c: sum(r["raised"][s][c] for s in r["graded"]) for c in next(iter(r["raised"].values()))}}
    if b["mode"] == "null":
        G["cells"] = {}
        for cand in ["pB", "E:1x"] + [f"rule:{st}" for st in V.STATES]:
            for la, a in LV:
                per = {}
                for s in r["graded"]:
                    m = r["graded"][s] - (r["refused"][s][cand] if cand.startswith("rule:") else 0)
                    k = r["hits"][s][cand][la]
                    lo, hi = cp(k, m)
                    if not tail_check(k, m, lo, hi): out["tail_checks_failed"] += 1
                    per[s] = {"k": k, "m": m, "all_n": r["graded"][s], "rate_a": k / m / a, "lo_a": lo / a, "hi_a": hi / a,
                              "class": cls(k, m, a)}
                w = max(per, key=lambda s: per[s]["hi_a"])
                anyabove = [s for s in per if per[s]["class"] == "above"]
                c = "above" if anyabove else "below" if all(p["class"] == "below" for p in per.values()) else "boundary"
                G["cells"][f"{cand}|{la}"] = {"worst": w, **per[w], "cell_class": c, "above_strategies": anyabove,
                                              "harvest": per.get("harvest")}
    else:
        G["power"] = {}
        for s in r["graded"]:
            G["power"][s] = {}
            for la, a in LV:
                n = r["graded"][s]; ref = r["refused"][s]["rule:1x"]
                G["power"][s][la] = {"n": n, "refused_1x": ref, "none": r["none"][s][la],
                                     **{c: r["hits"][s][c][la] for c in r["hits"][s]}}
    out["groups"][g] = G
for h, c in acc:
    g, _, st = c.split(":")
    G = out["groups"][g]
    row = {"cell": c, "half": h, "group": g, "state": st, "levels": {}}
    for la, _ in LV:
        row["levels"][la] = G["cells"][f"rule:{st}|{la}"]
    row["class"] = ("above" if any(v["cell_class"] == "above" for v in row["levels"].values()) else
                    "below" if all(v["cell_class"] == "below" for v in row["levels"].values()) else "boundary")
    row["strict"] = g in DECISION or "-com-rare-c" in g
    out["acceptance"].append(row)
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("cells", len(out["acceptance"]), "tail_checks_failed", out["tail_checks_failed"])
print("classes", {k: sum(r["class"] == k for r in out["acceptance"]) for k in ("below", "boundary", "above")})
