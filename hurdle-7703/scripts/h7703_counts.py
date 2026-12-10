"""7703's public counts, read-only, from the results `launch verdict` opened (out/redteam/hurdle-pool-7703/results).

Writes OUTDIR/counts.csv and OUTDIR/power.csv, the compact form of the 34 result files that docs/hurdle-7703/ publishes
in their place, so that every interval and the verdict can be recomputed from the counts alone (recompute.py there).

Before anything is read: the sha256 of SHA256SUMS equals verdict.json's `results_SHA256SUMS_sha256`, the result files
are exactly SHA256SUMS's, and every file hashes to its line. Each output row names its result file and that sha256.

counts.csv, one row per null group, rule state, level and strategy (the 25 null groups, the rule at its four states):
  paths, viol, viol_pair   the group's paths and its S1 counts (plan section 6), on each of its rows
  role       acceptance: (group, state) is one of the 51 cells the configs pre-register; information: any other
  passes     hits at that level; graded: the strategy's trials; refused: those the guard refused at that state;
  used       graded - refused, the trials the cell is read on (plan section 5)
  rate       passes / used; lo95, hi95: the exact 95% Clopper-Pearson interval; lo99: the exact 99% lower end
  class      above if lo99 > alpha, below if hi95 < alpha, boundary otherwise (plan section 5)
  worst      1 for the strategy with the largest hi95 (the first in record order on a tie), as h7703_cells.py takes it
power.csv, one row per power group, strategy and level: trials (graded), refused at 1x, and the passes of no charge
(none), pB, E at 1x and the rule at each state, as h7703_cells.py's power reading has them.

Floats are Python's repr. Run from the repository root, as h7703_cells.py:
  PYTHONPATH=. nice -n 19 uv run --locked --extra test python tools/redteam/scratch/h7703_counts.py OUTDIR
"""
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, "tools/redteam/scratch")
from h7805_analyze import cp            # noqa: E402  (7805's exact interval, as h7703_cells.py uses it)
from tools.redteam import hurdle_pool_v3 as V    # noqa: E402
from tools.redteam import launch as L            # noqa: E402

RES = Path("out/redteam/hurdle-pool-7703/results")
VERDICT = Path("out/redteam/hurdle-pool-7703/verdict.json")
LV = (("0.045", 0.045), ("0.045/5", 0.009), ("0.045/20", 0.00225))
COUNTS = ["half", "group", "paths", "viol", "viol_pair", "candidate", "role", "level", "alpha", "strategy", "passes", "graded", "refused",
          "used", "rate", "lo95", "hi95", "lo99", "class", "worst", "result_file", "result_sha256"]
POWER_CANDS = ["none", "pB", "E:1x"] + [f"rule:{st}" for st in V.STATES]
POWER = ["half", "group", "paths", "viol", "viol_pair", "strategy", "level", "alpha", "trials", "refused_1x", *POWER_CANDS,
         "result_file", "result_sha256"]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sums() -> dict:
    raw = (RES / "SHA256SUMS").read_bytes()
    verdict = json.loads(VERDICT.read_text())
    if sha(raw) != verdict["results_SHA256SUMS_sha256"]:
        raise SystemExit("SHA256SUMS does not hash to verdict.json's results_SHA256SUMS_sha256")
    out = {}
    for line in raw.decode().splitlines():
        h, name = line.split("  ", 1)
        out[name] = h
    present = sorted(p.name for p in RES.iterdir() if p.name != "SHA256SUMS")
    if present != sorted(out):
        raise SystemExit(f"the result files are not SHA256SUMS's: {sorted(set(present) ^ set(out))[:5]}")
    for name, h in out.items():
        if sha((RES / name).read_bytes()) != h:
            raise SystemExit(f"{name} does not hash to its SHA256SUMS line")
    return out


def klass(k: int, m: int, a: float, hi: float) -> str:
    return "above" if cp(k, m, 0.99)[0] > a else "below" if hi < a else "boundary"


def csv_text(header: list, rows: list) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def main(outdir: Path) -> None:
    hashes = sums()
    cfgs = {h: L.load_config(Path(f"tools/redteam/runs/hurdle-pool-7703-{h}.json"))[0] for h in "AB"}
    accept = {c for cfg in cfgs.values() for c in cfg["acceptance"]}
    counts, power = [], []
    for h, cfg in cfgs.items():
        for b in cfg["blocks"]:
            g = f"{b['world']}-{b['mode']}"
            name = f"{g}.jsonl"
            r = V.merge([json.loads(x) for x in (RES / name).read_text().splitlines()])   # the frozen task's merge
            tie = [name, hashes[name]]
            if b["mode"] == "null":
                for st in V.STATES:
                    cand = f"rule:{st}"
                    role = "acceptance" if f"{g}:{cand}" in accept else "information"
                    for la, a in LV:
                        rows = []
                        for s in r["graded"]:
                            n, ref, k = r["graded"][s], r["refused"][s][cand], r["hits"][s][cand][la]
                            m = n - ref
                            lo, hi = cp(k, m)
                            rows.append([h, g, r["n"], r["viol"], r["viol_pair"], cand, role, la, repr(a), s, k, n, ref, m, repr(k / m), repr(lo),
                                         repr(hi), repr(cp(k, m, 0.99)[0]), klass(k, m, a, hi), 0, *tie])
                        w = max(range(len(rows)), key=lambda i: float(rows[i][COUNTS.index("hi95")]))
                        rows[w][COUNTS.index("worst")] = 1
                        counts += rows
            else:
                for s in r["graded"]:
                    for la, a in LV:
                        power.append([h, g, r["n"], r["viol"], r["viol_pair"], s, la, repr(a), r["graded"][s], r["refused"][s]["rule:1x"],
                                      r["none"][s][la], *(r["hits"][s][c][la] for c in POWER_CANDS[1:]), *tie])
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "counts.csv").write_text(csv_text(COUNTS, counts))
    (outdir / "power.csv").write_text(csv_text(POWER, power))
    cell = lambda x: (x[COUNTS.index("group")], x[COUNTS.index("candidate")])          # noqa: E731
    print("counts", len(counts), "power", len(power),
          "acceptance cells", len({cell(x) for x in counts if x[COUNTS.index("role")] == "acceptance"}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
