"""Recompute 7703's verdict from the published counts, with Python's standard library alone (3.8 or later).

    python3 recompute.py [DIR]          DIR: this folder (the default); exit 0 iff every check passes

What it checks, from the files of this folder only (nothing else is read, nothing is written, no network):
  1. The spec: HURDLE_E_RULE_SPEC.md hashes to the sha256 that HURDLE_FROZEN.json pins.
  2. The two configs (configs/): each one's config hash (sha256 of its JSON with sorted keys and no spaces, less its
     "estimate") equals the one results/verdict.json records for its half; both are confirmatory, seed 7703.
  3. The results' hashes: results/SHA256SUMS hashes to verdict.json's results_SHA256SUMS_sha256; it lists one file per
     block of the configs (34); every row of counts.csv and power.csv names its group's file and that file's sha256.
  4. Paths: each group's paths equal its block's in the config; their sum equals verdict.json's units times the
     configs' chunk (20 paths a unit); each half's units equal verdict.json's.
  5. The 51 acceptance cells: the rows marked acceptance are exactly the cells the configs pre-register.
  6. Every row of counts.csv: used = graded - refused; rate = passes / used; the stored exact interval ends are the
     Clopper-Pearson ends (each verified at its tail probability: 0.025 for the 95% ends, 0.005 for the 99% lower end);
     the class is recomputed from the binomial tails at alpha itself (above: P(X >= passes) < 0.005 at alpha, that is
     the 99% lower end above alpha; below: P(X <= passes) < 0.025, the 95% upper end below alpha; boundary otherwise);
     the worst strategy is the one with the largest upper end (the first in file order on a tie).
     With --full, every end is also recomputed by bisection (7805's cp, below, as h7703_cells.py used it) and compared.
  7. The verdict, plan section 6: S1, no violation in any group; S2, no acceptance cell above, and every acceptance
     cell of the strict set (the four decision worlds, the six premium worlds and the four noise worlds) below; S3, the
     harvester above in no acceptance cell. A cell is above if any strategy is, below only if every strategy is.

Printed: one JSON object, the checks failed (none, if it passes), the verdict, and the figures the README quotes.
"""
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

LEVELS = {"0.045": 0.045, "0.045/5": 0.009, "0.045/20": 0.00225}
DECISION = {"u500-com-null", "u500-com-rare-null", "u50-com-rare-null", "u50-com-null"}
TOL = 1e-8


# ---------------------------------------------------------------- 7805's exact interval (h7805_analyze.py), verbatim
def betacf(a, b, x):
    MAXIT, EPS, FPMIN = 10000, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > FPMIN else FPMIN); h = d
    for m in range(1, MAXIT):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = FPMIN if abs(d) < FPMIN else d
        c = 1 + aa / c; c = FPMIN if abs(c) < FPMIN else c
        d = 1 / d; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = FPMIN if abs(d) < FPMIN else d
        c = 1 + aa / c; c = FPMIN if abs(c) < FPMIN else c
        d = 1 / d; de = d * c; h *= de
        if abs(de - 1) < EPS: break
    return h
def ibeta(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    bt = math.exp(lbt)
    if x < (a + 1) / (a + b + 2): return bt * betacf(a, b, x) / a
    return 1 - bt * betacf(b, a, 1 - x) / b
def binv(a, b, p):
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if ibeta(a, b, mid) < p: lo = mid
        else: hi = mid
    return (lo + hi) / 2
def cp(k, n, conf=0.95):
    al = 1 - conf
    lo = 0.0 if k == 0 else binv(k, n - k + 1, al / 2)
    hi = 1.0 if k == n else binv(k + 1, n - k, 1 - al / 2)
    return lo, hi

# ---------------------------------------------------------------- the checks

def sha(b):
    return hashlib.sha256(b).hexdigest()


def config_hash(cfg):
    return sha(json.dumps({k: v for k, v in cfg.items() if k != "estimate"}, sort_keys=True, separators=(",", ":")).encode())


def strict(group):
    return group in DECISION or "-com-rare-c" in group


def lower_tail(k, m, p):
    """P(X <= k), X ~ Binomial(m, p)."""
    return 1.0 if k >= m else 1.0 - ibeta(k + 1, m - k, p)


def upper_tail(k, m, p):
    """P(X >= k), X ~ Binomial(m, p)."""
    return 1.0 if k <= 0 else ibeta(k, m - k + 1, p)


def klass(k, m, a):
    if upper_tail(k, m, a) < 0.005:
        return "above"
    return "below" if lower_tail(k, m, a) < 0.025 else "boundary"


def ends_ok(k, m, lo, hi, lo99):
    ok = (lo == 0.0) if k == 0 else abs(upper_tail(k, m, lo) - 0.025) < TOL
    ok &= (hi == 1.0) if k == m else abs(lower_tail(k, m, hi) - 0.025) < TOL
    ok &= (lo99 == 0.0) if k == 0 else abs(upper_tail(k, m, lo99) - 0.005) < TOL
    return ok


def main(argv):
    full = "--full" in argv
    args = [a for a in argv if a != "--full"]
    d = Path(args[0]) if args else Path(__file__).resolve().parent
    failed = []

    def check(name, ok):
        if not ok:
            failed.append(name)

    frozen = json.loads((d / "HURDLE_FROZEN.json").read_text())
    check("spec_sha256", sha((d / "HURDLE_E_RULE_SPEC.md").read_bytes()) == frozen["spec"]["sha256"])
    verdict = json.loads((d / "results/verdict.json").read_text())
    cfgs = {h: json.loads((d / f"configs/hurdle-pool-7703-{h}.json").read_text()) for h in "AB"}
    halves = {x["half"]: x for x in verdict["halves"]}
    chunk = {cfg["chunk"] for cfg in cfgs.values()}
    check("one_chunk", len(chunk) == 1)
    chunk = chunk.pop()
    for h, cfg in cfgs.items():
        check(f"{h}_config_hash", config_hash(cfg) == halves[h]["config_hash"])
        check(f"{h}_seed_mode", cfg["seed"] == verdict["seed"] == 7703 and cfg["mode"] == "confirmatory")
        check(f"{h}_units", sum(b["paths"] for b in cfg["blocks"]) == halves[h]["units"] * chunk)
    raw = (d / "results/SHA256SUMS").read_bytes()
    check("SHA256SUMS_sha256", sha(raw) == verdict["results_SHA256SUMS_sha256"])
    sums = dict(reversed(line.split("  ", 1)) for line in raw.decode().splitlines())
    blocks = {f"{b['world']}-{b['mode']}": (h, b) for h, cfg in cfgs.items() for b in cfg["blocks"]}
    check("SHA256SUMS_one_file_per_block", sorted(sums) == sorted(f"{g}.jsonl" for g in blocks)
          and len(sums) == verdict["groups"])
    counts = list(csv.DictReader(open(d / "results/counts.csv", newline="")))
    power = list(csv.DictReader(open(d / "results/power.csv", newline="")))
    groups = {}
    for r in counts + power:
        check(f"tie:{r['group']}", r["result_file"] == f"{r['group']}.jsonl" and sums.get(r["result_file"]) == r["result_sha256"])
        groups.setdefault(r["group"], (r["half"], int(r["paths"]), int(r["viol"]), int(r["viol_pair"])))
        check(f"group_fields:{r['group']}", groups[r["group"]] == (r["half"], int(r["paths"]), int(r["viol"]), int(r["viol_pair"])))
    check("every_block_in_the_counts", sorted(groups) == sorted(blocks))
    for g, (h, paths, _, _) in groups.items():
        check(f"paths:{g}", g in blocks and blocks[g][0] == h and blocks[g][1]["paths"] == paths
              and (blocks[g][1]["mode"] == "null") == any(r["group"] == g for r in counts))
    total = sum(p for _, p, _, _ in groups.values())
    check("paths_total", total == verdict["units"] * chunk)
    accept = sorted(c for cfg in cfgs.values() for c in cfg["acceptance"])
    marked = sorted({f"{r['group']}:{r['candidate']}" for r in counts if r["role"] == "acceptance"})
    check("acceptance_cells", marked == accept and len(accept) == 51)
    check("roles", {r["role"] for r in counts} <= {"acceptance", "information"}
          and all((f"{r['group']}:{r['candidate']}" in accept) == (r["role"] == "acceptance") for r in counts))

    cells = {}
    for r in counts:
        k, n, ref, m = int(r["passes"]), int(r["graded"]), int(r["refused"]), int(r["used"])
        a = float(r["alpha"])
        lo, hi, lo99 = float(r["lo95"]), float(r["hi95"]), float(r["lo99"])
        where = f"{r['group']}|{r['candidate']}|{r['level']}|{r['strategy']}"
        check(f"used:{where}", m == n - ref and m > 0 and 0 <= k <= m and LEVELS[r["level"]] == a)
        check(f"rate:{where}", float(r["rate"]) == k / m)
        check(f"interval:{where}", lo <= k / m <= hi and lo99 <= lo and ends_ok(k, m, lo, hi, lo99))
        if full:
            check(f"interval_full:{where}", abs(cp(k, m)[0] - lo) < 1e-12 and abs(cp(k, m)[1] - hi) < 1e-12
                  and abs(cp(k, m, 0.99)[0] - lo99) < 1e-12)
        c = klass(k, m, a)
        check(f"class:{where}", c == r["class"] and (c != "below" or hi < a) and (c != "above" or lo99 > a))
        cells.setdefault((r["group"], r["candidate"], r["level"]), []).append(r)
    for key, rows in cells.items():
        w = max(range(len(rows)), key=lambda i: float(rows[i]["hi95"]))
        check(f"worst:{'|'.join(key)}", [int(x["worst"]) for x in rows] == [int(i == w) for i in range(len(rows))])

    def cell_class(rows):
        cl = [x["class"] for x in rows]
        return "above" if "above" in cl else "below" if all(x == "below" for x in cl) else "boundary"

    acc = {k: v for k, v in cells.items() if v[0]["role"] == "acceptance"}
    per_cell = {}
    for (g, cand, la), rows in acc.items():
        per_cell.setdefault(f"{g}:{cand}", {})[la] = cell_class(rows)
    cls = {c: ("above" if "above" in v.values() else "below" if all(x == "below" for x in v.values()) else "boundary")
           for c, v in per_cell.items()}
    s1 = sum(v for _, _, v, _ in groups.values()) + sum(v for _, _, _, v in groups.values())
    s2 = (not any(v == "above" for v in cls.values())
          and all(v == "below" for c, v in cls.items() if strict(c.split(":")[0])))
    s3 = not any(x["class"] == "above" for rows in acc.values() for x in rows if x["strategy"] == "harvest")
    levels = [cell_class(rows) for rows in acc.values()]

    def ratio(r, f):
        return round(float(r[f]) / float(r["alpha"]), 3)

    worst_acc = [rows[[int(x["worst"]) for x in rows].index(1)] for rows in acc.values()]
    top = max(worst_acc, key=lambda r: float(r["hi95"]) / float(r["alpha"]))
    strict_top = max((r for r in worst_acc if strict(r["group"])), key=lambda r: float(r["hi95"]) / float(r["alpha"]))
    info20 = [(cell_class(rows), max(float(x["rate"]) for x in rows if x["worst"] == "1") / 0.00225)
              for (g, cand, la), rows in cells.items() if rows[0]["role"] == "information" and la == "0.045/20"]
    refused = {}
    for r in counts:
        if r["candidate"] == "rule:1x" and r["level"] == "0.045":
            t = refused.setdefault(r["group"], [0, 0])
            t[0] += int(r["refused"])
            t[1] += int(r["graded"])
    share = sorted((t[0] / t[1], g) for g, t in refused.items())
    pw = {(r["group"], r["strategy"], r["level"]): r for r in power}

    def prate(g, s, c):
        r = pw[(g, s, "0.045")]
        return round(int(r[c]) / int(r["trials"]), 5)

    above20 = [x for c, x in info20 if c == "above"]
    out = {
        "failed": failed[:50], "n_failed": len(failed), "full": full,
        "recomputed_from_the_counts": {
            "of": "hurdle-pool-7703", "seed": cfgs["A"]["seed"] if cfgs["A"]["seed"] == cfgs["B"]["seed"] else None,
            "groups": len(groups),
            "units": total // chunk, "results_SHA256SUMS_sha256": sha(raw),
            "halves": [{"half": h, "config_hash": config_hash(cfgs[h]),
                        "units": sum(b["paths"] for b in cfgs[h]["blocks"]) // chunk} for h in "AB"]},
        "verdict": {
            "acceptance_cells": len(cls), "below": sum(v == "below" for v in cls.values()),
            "boundary": sum(v == "boundary" for v in cls.values()), "above": sum(v == "above" for v in cls.values()),
            "cell_levels": len(levels), "cell_levels_below": levels.count("below"),
            "strict_cells": sum(strict(c.split(":")[0]) for c in cls),
            "S1_violations": s1, "S1": s1 == 0, "S2": s2, "S3": s3, "claim_stands": s1 == 0 and s2 and s3},
        "figures": {
            "null_groups": len(refused), "paths": total,
            "largest_upper_end_over_alpha": {"cell": f"{top['group']}:{top['candidate']}", "level": top["level"],
                                             "strategy": top["strategy"], "passes": int(top["passes"]),
                                             "used": int(top["used"]), "rate": ratio(top, "rate"),
                                             "lo95": ratio(top, "lo95"), "hi95": ratio(top, "hi95")},
            "largest_upper_end_over_alpha_strict": {"cell": f"{strict_top['group']}:{strict_top['candidate']}",
                                                    "level": strict_top["level"], "strategy": strict_top["strategy"],
                                                    "passes": int(strict_top["passes"]), "used": int(strict_top["used"]),
                                                    "rate": ratio(strict_top, "rate"), "lo95": ratio(strict_top, "lo95"),
                                                    "hi95": ratio(strict_top, "hi95")},
            "understated_floor_cells_at_0.045/20": {
                "cells": len(info20), "above": len(above20), "below": sum(c == "below" for c, _ in info20),
                "boundary": sum(c == "boundary" for c, _ in info20),
                "above_rate_over_alpha_min": round(min(above20), 2) if above20 else None,
                "above_rate_over_alpha_max": round(max(above20), 2) if above20 else None},
            "guard_refused_share_rule_1x": {"min": [round(share[0][0], 4), share[0][1]],
                                            "max": [round(share[-1][0], 4), share[-1][1]]},
            "power_at_0.045": {"u50-com all": {"rule:1x": prate("u50-com-power", "all", "rule:1x"),
                                               "pB": prate("u50-com-power", "all", "pB")},
                               "u50-com ls_all": {"rule:1x": prate("u50-com-power", "ls_all", "rule:1x"),
                                                  "pB": prate("u50-com-power", "ls_all", "pB")}}},
    }
    print(json.dumps(out, indent=1))
    return 0 if not failed and out["verdict"]["claim_stands"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
