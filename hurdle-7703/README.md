# The crash-premium hurdle: its pre-registered test (seed 7703)

lockrun grades a strategy's holdout returns. A strategy can look skilled when it is only collecting a crash premium:
it earns a small steady return for carrying a rare crash, and in a holdout where no crash happens it looks like real
skill. The hurdle charges that premium before grading. Its rule, Ek1.35 with a validity guard, is specified in
[HURDLE_E_RULE_SPEC.md](HURDLE_E_RULE_SPEC.md). This folder is the evidence for the test of that rule on simulated data
and for the claim the test supports. **Simulated data only, not market data. The rule is not yet wired into lockrun's
service:** it exists as code (`lockrun/crash_floor.py`), and nothing in the service calls it yet.

## What was frozen, and when (7 December 2026)

- **The rule and its claim:** [HURDLE_E_RULE_SPEC.md](HURDLE_E_RULE_SPEC.md), sha256
  `6dd41fb3e9c742985772ca1528ae3de7bbbcd53b41a8978cfabaad376a1cb438`. It is byte for byte the spec that was approved and
  frozen on 7 December 2026 (lockrun commit 1bbde33), and [HURDLE_FROZEN.json](HURDLE_FROZEN.json) pins that sha256 and
  the rule's two code files.
- **The test's plan:** [HURDLE_E_7703_PLAN.md](HURDLE_E_7703_PLAN.md), sha256
  `5352c0154533a871b7dbd4365676b29d6aa41b22ec83868a9c30ebf13a494e0a`, as approved on 7 December 2026 (lockrun commit
  e994859). Its sections 1 and 3 to 6 (what the test decides, the 51 conditions, the worlds and counts, the levels and
  classes, the pass criteria) are unchanged since the freeze at 1bbde33. Between the two commits only its title, its
  pins (section 2), its cost and schedule (section 7: the run split into two halves on two nights, every result sealed)
  and section 8 changed.
- **The 51 conditions:** the two configs in [configs/](configs/) list them (`acceptance`), with the seed tag 7703, the
  worlds and the number of paths of each. Their hashes are recorded in [results/verdict.json](results/verdict.json).
- **Frozen on 7 December 2026; the frozen files and their hashes are published here.** verdict.json records when the
  results were assembled (`assembled`, 9 December 2026).
- **Stale titles:** the spec's title and first paragraph still say "UNAPPROVED, not frozen", and the plan's title
  says "DRAFT, UNAPPROVED". Both are frozen byte for byte, so they were not edited: the real state is in
  HURDLE_FROZEN.json (approved 7 December 2026).

## What was tested

- **Worlds where no strategy has any edge:** 25 simulated worlds (the configs' `null` blocks), with 850,000 paths in
  all. A further 9 worlds with a true edge (160,000 paths) measure the rule's cost. In total there are 34 worlds and
  1,010,000 paths.
- **Every strategy of each world's set was graded.** That includes the short-group harvester, which is built to
  exploit the charge: from the history alone, it picks the short book to which the rule's earlier version gave the
  most credit against the baseline charge.
- **The measure:** in each condition (a world and a floor state of the rule), the rate at which the worst strategy
  passed. It was read at three levels: 4.5%, 0.9% and 0.225% (0.045, 0.045/5 and 0.045/20).
- **Classes (plan section 5):** a cell is *below* when the upper end of its exact 95% interval is below the level, and
  *above* when the lower end of its exact 99% interval is above it. A cell is below only if every strategy is.
- **The pass criterion (plan section 6):**
  - no acceptance cell above;
  - every cell of the 22 strict ones (the four decision worlds, the six premium worlds, the four noise worlds) below;
  - the harvester above in no acceptance cell;
  - no violation of monotonicity on any path.

## The result

- **All 51 conditions were below the nominal false-pass rate, at all three levels** (153 of 153 cell-levels; none at
  the boundary, none above). Monotonicity held on every path (0 violations).
- **The largest measured rate, and the smallest margin across all 51 conditions:** 0.79 times the nominal rate, with
  the upper end of its interval at 0.83. This is the harvester in the 50-asset world u50-ind at 4.5%: 1,416 passes in
  40,000 trials.
- **Among the 22 strict conditions, the smallest margin:** GARCH market volatility at a crash premium of 0.192, at
  0.225%. It had 16 passes in 19,012 trials, 0.37 times the nominal rate (interval 0.21 to 0.61).
- **The guard refused from 0% to 24% of trials per world** as too noisy to grade (skew-jumps 0.00%, u500-com 23.96%).
  A refused trial is not graded.

## The conditions, and what is excluded

The claim (spec section 5.1) holds only under these conditions:
- the crash floor in force for every asset is at least that asset's true crash premium;
- premiums from 0.048 to 0.384 in each asset's daily risk units, in universes of 50 and 500 assets (10 assets at
  0.048 only), plus the worlds with skewed returns (skew-decade, skew-rare, skew-jumps, garch-skew in the configs);
- daily data only, with the histories tested: 2,500 days of returns, or 10,000 days for one 50-asset world;
- GARCH market volatility only at 500 assets with premiums up to 0.192, and in one skewed world (garch-skew);
- 1,250-day histories only at 500 assets and premiums up to 0.192;
- only the trials the guard admits.

Excluded, and not measured by 7703:
- a floor below the premium (below);
- GARCH at a premium of 0.384;
- 1,250-day histories or GARCH with fewer than 500 assets, or at a premium above 0.192;
- GARCH and a 1,250-day history together;
- histories shorter than 1,250 days;
- steps other than daily;
- other crash structures.

None of these is pending: each would need a new test.

## When the floor understates the premium

The test does not show false-pass control when the floor in force is below the true premium. Those cells were
measured as information, as the plan pre-stated. At 0.225%, 33 of the 49 such cells were above the nominal rate,
from 2.99 to 144 times it, and the other 16 were below.

## What it costs

The rule charges books that are exposed to a common crash. With a true edge, at 4.5% and the floor at the premium:
- a diversified book exposed to an unhedged common crash (u50-com `all`) passed 0.7% of the time (a refused trial
  counts as no pass), against 45.4% under the earlier baseline charge (pB);
- a hedged book (u50-com `ls_all`) passed 42.7%, against 44.2%.

Every power figure, per world, strategy and level, is in [results/power.csv](results/power.csv).

## The files

| file | what it is |
|--|--|
| [HURDLE_E_RULE_SPEC.md](HURDLE_E_RULE_SPEC.md), [HURDLE_FROZEN.json](HURDLE_FROZEN.json) | the frozen rule and its pins |
| [HURDLE_E_7703_PLAN.md](HURDLE_E_7703_PLAN.md) | the approved plan |
| [configs/](configs/) | the two pre-registered configs (halves A and B) |
| [results/verdict.json](results/verdict.json) | what the launcher recorded when it read the results: seed, units, groups, each half's config hash, and the sha256 of SHA256SUMS |
| [results/SHA256SUMS](results/SHA256SUMS) | the sha256 of each of the 34 result files |
| [results/counts.csv](results/counts.csv) | every null world, rule state, level and strategy: passes, graded, refused, the rate, its exact intervals and class; each row names its result file and that file's sha256 |
| [results/power.csv](results/power.csv) | the 9 worlds with an edge: trials, refusals and passes per candidate |
| [recompute.py](recompute.py) | recomputes every interval and the verdict from the files above, with Python's standard library alone |
| [scripts/](scripts/) | the scripts that read the cells and wrote the counts; they need lockrun's source tree and the result files, so here they are for reading |

Run `python3 recompute.py` in this folder (or `python3 recompute.py --full`, which also recomputes every interval end
by bisection, about 15 seconds). It exits 0 only if every check passes, and prints the verdict and every figure quoted
above.

## What you can check from this folder alone, and what you cannot

You can check:
- the spec's sha256 against HURDLE_FROZEN.json;
- each config's hash against verdict.json;
- that SHA256SUMS hashes to the value verdict.json records, and that it lists exactly one result file per world of the
  configs;
- that every count row names its world's result file and that file's sha256;
- that the paths add up to 1,010,000 (verdict.json's 50,500 units of 20 paths);
- that the rows marked acceptance are exactly the configs' 51 cells;
- every interval, class and worst strategy, and the verdict under plan section 6.

You cannot check, from this folder:
- **that the counts are those of the result files.** The 34 result files (about 300 MB) are not published. They are
  available on request. Each one's sha256 must equal its line in SHA256SUMS, and SHA256SUMS must hash to
  `45d52edff35ccc3640be985a11333eade24cb3666d5497d172d0ef7180c6587c`, verdict.json's value. With them,
  `scripts/h7703_counts.py` regenerates counts.csv and power.csv byte for byte.
- **the run itself:** its units, keys, logs and the code at the pinned commit are not public, so this folder shows
  the frozen files, the pre-registered conditions and the counts with their hashes, and not how or when the results
  were produced.
- **that the simulated worlds resemble any market.** That is not claimed.

File names in code formatting (`lockrun/...`, `tools/...`) refer to lockrun's source tree, which is not in this
repository.
