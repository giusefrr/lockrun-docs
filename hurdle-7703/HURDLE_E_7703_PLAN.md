# The confirmatory plan for Ek1.35 with its validity guard, seed tag 7703 (DRAFT, UNAPPROVED, NOT STARTED)

**Status: the spec APPROVED and the rule FROZEN (7 December 2026); both halves APPROVED (7 December 2026, in their provenance files), not started. 7703 has never been run**;
the start of each half is the owner's, by hand, from a Terminal. Rewritten 6 December 2026 after the owner's
decision (Ek1.35 frozen with a validity guard, Ed rejected), on `hurdle-diag`, local only. 7805 was the last exploration
run: no further exploration seed is planned. It pins the rule text it would confirm and the config that would run:

| | sha256 |
|--|--|
| `docs/HURDLE_E_RULE_SPEC.md` (the rule Ek1.35 with its guard: approved 7 Dec 2026, frozen in `docs/HURDLE_FROZEN.json`, commit 1bbde33) | `6dd41fb3e9c742985772ca1528ae3de7bbbcd53b41a8978cfabaad376a1cb438` |
| `tools/redteam/runs/hurdle-pool-7703-A.json` (file) | `c9ba758748dc757d646a7b805556e02eaa8e846defbc7335c2232a7a764f6c1f` |
| its config hash (`launch.config_hash`: the config less its estimate) | `b9df609093ecf75ab0b1de7f20f8aa1cea9ecd08a6a4e8d49e8137259bc203b7` |
| `tools/redteam/runs/hurdle-pool-7703-B.json` (file) | `a4e353ed7673fcb4b530ac16b9267d99cb10d5697710eb07c7f5359db0cd00ac` |
| its config hash | `0d373f3c992497391b4fcb516d1a9a88077223e422ba88b5fb2b187ceadb6a45` |
| the code pin of both (`hurdle-pool-7703-A/B.PROVENANCE.md`): commit `3e46a487957005df1f64a2d1c69c01a38c0db146`, code hash | `a410b63e5417e8ffe1ee126526c512eed49e44a88fa511f03bf75c22158a63aa` |
| the run key's public file `tools/redteam/runs/hurdle-pool-7703.runkey.pub` (both halves seal every unit to it) | `5935bff1d605dd1b5f3ff0aee921d11f0d0b8c52b913f2669c03144d42f493e2` (created by its owner 7 Dec 2026; pinned in both provenance files) |

If the spec changes, this plan is void and is rewritten. Approval is recorded in the provenance file, never here.

## 1. What 7703 decides

Whether the rule (Ek1.35 with its guard), as the spec states it, holds the claim of spec section 5.1 on fresh paths: size at most alpha at 0.045,
0.045/5 and 0.045/20, in every acceptance cell. Nothing is tuned on 7703: a failing acceptance cell stops the run's
reading, is reported, and no definition is changed on these paths (HURDLE_SPEC section 8).

## 2. What is fixed first

Done: the rule in code with its guard, the CRO records, the confirmatory task, and the launcher's two 7805 defects (spec
section 6, items 1 to 7; 6 December 2026). 7 December 2026: the owner approved the spec, and `docs/HURDLE_FROZEN.json`
pins `lockrun/hurdle.py` and `lockrun/crash_floor.py` (commit 1bbde33; the launcher refuses confirmatory mode without
it, and each unit checks it again); the owner chose the two halves (section 7), and the launcher seals a half's results
until both are complete (commit 2d5e5af); the two configs and their provenance, pinned to that code. Open, in order:

0. The run key (`tools/redteam/runkey.py`): created by its owner in his own Terminal (`python -m tools.redteam.runkey
   create --run hurdle-pool-7703`; the passphrase shown once, typed back, never in a file or a chat), its public file
   committed and its sha256 pinned in both provenance files. Every unit of both halves is written sealed to it: no
   plaintext result is ever on disk, and only `launch verdict` opens them, with the passphrase typed at a terminal.
1. The owner's approval of each half's config and code pin, recorded in `hurdle-pool-7703-A.PROVENANCE.md` and
   `hurdle-pool-7703-B.PROVENANCE.md`. Any code change re-pins both.
2. Night A: a clean tree, AC power, `start` by hand from a Terminal at 8 workers (the line `launch plan` prints); the
   half ends SEALED, with no results.
3. Night B: the same for B.
4. `launch verdict` on both run directories, once, by the owner at a terminal (`--runkey-private`, the passphrase typed):
   the verdict on all 51 acceptance cells.

## 3. Candidates and acceptance cells

Candidates in every group: pB; **the rule** (family `rule`: Ek1.35 with the guard, `crash_floor.RULE`) at the states 1x,
def0.06, H0.048 and 0.5x; E at 1x (the no-margin control). Nothing else: a confirmatory config naming another family is
refused by the task. A book the guard refuses is not graded and is counted (`refused`); 7805's books give the expected
rates (spec 5.6: 0.10% to 18.30% per null world: about 1 to 1.6% on i.i.d. rare-crash histories, 4.3 and 5.0% with GARCH volatility, 14 to 18% with a frequent common crash or a 5T history).

**Acceptance cells** are the rule at each state whose floor is at least the world's true premium on every asset
(`hurdle_e.truth_vec` against `floor_vec`, derived by the task, `hurdle_pool_v3.acceptance_cells`, before any path is drawn;
the config lists exactly these and the task refuses any other list, so the config hash pins them): 1x in every null world
(25); def0.06 and H0.048 where the premium is at most 0.048 (13 each); never 0.5x. **51 acceptance cells.** Every other
cell is information. Pre-stated as expected to fail, so nobody reads them as a surprise: the rule at 0.5x in every
rare-crash world, and at def0.06 and H0.048 in every world with premium above 0.06 (7805: 2.8 to 117 alpha at /20); E at
1x above premium 0.048 at m = 500 (2.6 to 44 alpha).

## 4. Worlds and counts (units of 20 paths)

Size, every strategy of the world's set (7802's, miners included, plus the short-group harvester).

| group | paths | why |
|--|--:|--|
| u500-com, u500-com-rare, u50-com-rare, u50-com | 70,000 / 50,000 / 50,000 / 70,000 | the decision worlds: 7804's counts |
| skew-decade, u10-com | 70,000 / 40,000 | as 7804 |
| u50-com-freq, u50-com-L40, mixed50 | 20,000 each | as 7804 |
| u10-ind, u50-ind, u500-ind | 40,000 each | 7804's 5,000 left u500-ind unresolved |
| skew-rare, skew-jumps, garch-skew | 40,000 each | HURDLE_SPEC's acceptance worlds; 7804's 5,000 resolved only to upper ends of 1.2 to 1.3 |
| u500-com-rare-c96, -c192, -c384; u50-com-rare-c96, -c192, -c384 | 20,000 each | the claim's premiums above 0.048 (7805: Ek1.35 at most 0.09 alpha) |
| u500-com-rare-c96-g, -c192-g (GARCH); u500-com-rare-c96-L5, -c192-L5 (5T) | 20,000 each | the claim's noisy histories; c192-g is the thinnest cell (7805: 0.36 alpha at /20, 16 hits) |

Power (information: Ek1.35's pass rate against pB and none; no criterion): u50-com 20,000, u50-none 20,000, u50-com-L40
10,000, mixed50 40,000, main, garch, t3 10,000 each, skew-rare and skew-jumps 20,000 each.

Resolution (exact 95%): at 20,000 paths a cell is below alpha at /20 with at most 31 hits; at 40,000 with at most 70.
The thinnest 7805 cell (0.36 alpha) expects about 16 hits in 20,000.

## 5. Levels and classes

Levels 0.045, 0.045/5, 0.045/20 (the 7804 and 7805 set). Fixed n per cell, exact (Clopper-Pearson) intervals, no
sequential look.

- **above**: the lower end of the exact 99% interval is above alpha (99%, not 95%, because several hundred worst-strategy cells are read);
- **below**: the upper end of the exact 95% interval is below alpha;
- **boundary**: neither.

## 6. Acceptance (in numbers)

- **S1 monotonicity.** Zero violations on every path of every group: no candidate pass without a pB pass (`viol`), and
  no rule pass without an E pass at the same state (`viol_pair`, at 1x where E runs).
- **S2 size.** No acceptance cell is above. Every acceptance cell of the decision worlds (the first row) and of the six
  premium worlds and four noise worlds is below. A boundary acceptance cell elsewhere (smoke or skew worlds) is listed as
  "not covered" and does not fail the run.
- **S3 harvester.** The short-group harvester has no acceptance cell above; `raised` is reported per group.
- **S4 power.** Reported per cell against pB; 7805's numbers with the guard are the expectation (spec 5.6: u50-com "all"
  0.9% of trials, refused 51.5%, 1.8% of the graded; `ls_all` 43.5%; `single` 27.6%).
- **S5 scope.** The information cells are reported next to the claim; a failing information cell is not a failure of
  the claim, and a failing acceptance cell is.
- **S6 guard.** The rule's refused counts are reported per group and state; a refusal is not a pass and not a failure.
  The expectation is 7805's per world (spec 5.6); the acceptance cells are read on the graded trials.
- **Nothing else is a criterion.**

## 7. Cost (wall = CPU / 8; unit seconds measured at 8 workers)

The config's `estimate` (`tools/redteam/scratch/make_7703.py`, read-only on the two runs' `timing.jsonl`):

| part | paths | CPU-h | source of the unit seconds |
|--|--:|--:|--|
| 7804's worlds (15 null groups) | 650,000 | 110.5 | 7804's run, 8 workers, its one start: mean wall per unit per group |
| 7805's ten premium and noise worlds | 200,000 | 49.1 | 7805's run, 8 workers, starts 1 and 3 only (start 2 throttled), x 1.17 for the harvester (7804 / 7805 on the two worlds both ran without and with it: 1.172, 1.174) |
| power (9 groups) | 160,000 | 6.7 | 7804's run, 8 workers |
| **total** | **1,010,000** | **166.3** | **about 20.8 h wall at 8 workers** |

The guard costs 0.5 ms a book against 8 ms for the crash-robust series every E-family charge already computes: inside the
error. One unit varies by up to 30%. Confirm on the first 50 units of a start (the launcher's progress lines): u500-com
should run at about 1,930 units an hour (14.9 s a unit, 8 workers); stop if it is below 1,450.

**20.8 hours is more than one night (about 10 h). Chosen by the owner (7 December 2026): two halves, A one night and B
the next**, two configs (`tools/redteam/runs/hurdle-pool-7703-A.json`, `-B.json`), each with its own provenance and pin:

| night | groups | paths | CPU-h | wall at 8 |
|--|--|--:|--:|--:|
| A | u500-com, u500-com-rare, u50-com-rare, u50-com (the decision worlds); the six premium worlds u500/u50-com-rare-c96, -c192, -c384; u500-com-rare-c96-g and -c96-L5 | 400,000 | 81.7 | 10.2 h |
| B | u500-com-rare-c192-g and -c192-L5; skew-decade, u10-com, u50-com-freq, u50-com-L40, mixed50, u10-ind, u50-ind, u500-ind, skew-rare, skew-jumps, garch-skew (null); the nine power groups | 610,000 | 84.6 | 10.6 h |

Both at seed tag 7703, unchanged: a path's streams are `[7703, 400 + world index, mode, chunk, ...]` and do not depend
on which config holds the group, so the two halves draw exactly the paths the single config draws, and no path is drawn
twice (the halves' groups are disjoint, their union is this plan's). **No one reads A's results before B is finished: the verdict is read once, after both halves, on
all 51 acceptance cells**, and the launcher enforces it: a completed half writes no `results/`, only `SEALED.json` (its
unit count and the sha256 of its unit files, no result), and `launch status` prints its progress only; `launch verdict
--run-dir out/redteam/hurdle-pool-7703-A --run-dir out/redteam/hurdle-pool-7703-B --out out/redteam/hurdle-pool-7703
--runkey-private ~/.lockrun/runkeys/hurdle-pool-7703.runkey` (sealed: every unit ciphertext on disk, opened in memory
with the passphrase typed at a terminal, never from a pipe) assembles the results only when both halves are sealed, from the same commit, seed, mode, task and environment, once
(a second verdict of the pair is refused). A holds 20 of the cells: 1x in its 12 null groups, def0.06 and H0.048 in its four decision worlds;
B the other 31). Each half is a little over 10 h at the estimate; with the 30% unit spread, either may need part
of a second night (a stop and the same start resume it, at foreground scheduling now).

## 8. Not decided here

Nothing. The split was chosen (section 7). Ed was rejected (spec 5.4). No exploration run precedes 7703.
