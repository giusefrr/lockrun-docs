# The crash-premium hurdle Ek1.35 with its validity guard: the rule to freeze (frozen CANDIDATE, UNAPPROVED, not frozen, not started)

**Status: UNAPPROVED. Nothing here is frozen.** `docs/HURDLE_FROZEN.json` does not exist, seed tag 7703 was never run,
and no file below is pinned by anything but this table. Rewritten 6 December 2026 on the owner's decision (below), after
exploration 7805 (seed tag 7805, 330,000 paths, run verified), on branch `hurdle-diag` (local only). The evidence:
`out/redteam/hurdle-pool-7805` and `out/redteam/hurdle-pool-7804`; the reports
`lockrun-vault/reports/2026-12-06-hurdle-freeze.md` (this revision), `2026-12-06-hurdle-7805-results.md` and
`2026-12-05-hurdle-7804-results.md`. Approving this text freezes the rule it states and the claim in section 5, nothing wider.

**The decision (Giuseppe Franzoni, 6 December 2026): Ek1.35 is the frozen candidate, with a validity guard. Ed is not
frozen; its noise estimator survives only as the guard.** The criterion written before 7805
(`docs/HURDLE_E_7805_EXPLORATION.md` section 4) reads: "If Ed holds where the fixed k does not (the GARCH world) it is the
rule; if a fixed k holds everywhere including GARCH, the simpler rule wins." Ek1.35 and Ed both hold in every cell where the
floor is at least the premium (section 5); 1.15 and 1.25 do not (GARCH, premium 0.192): the criterion picks the fixed k.
A fixed k is validated only up to the noise 7805 measured, so outside that envelope the rule refuses and says why; it
never grades silently (section 1, the guard). Ed is recorded in section 5.4 as the rejected alternative, with why.

## 1. The rule (exact)

Everything is per book `w` (a weight vector) at each threshold `u` in {2, 3, 4}, in the book's own risk units, on the
history rows the researcher declared. The grading form is `shortfall_net` (`lockrun/hurdle.py`), unchanged.

**History series.** `y(w)` is the book's history series as `lockrun/hurdle.py` already takes it (HURDLE_SPEC 1.2).
`y_c(w)` is the same returns over a crash-robust risk: `crash_floor.calm_series` (rolling MAD, window 60, 20 warmup,
active where the risk is > 0 and at least 0.1 of its median), the same function the evidence record uses.

**pB, the baseline charge** (7802's form). With `own_a(u) = net_tail(y^a, u)` per asset `a` over its own history,
`grp_a(u)` the pooled rate of `a`'s declared group (`hurdle.group_rates`: the group's `tail_sum` over its total steps),
and `Lambda_a(w)` the loadings (`hurdle.loadings`):

    pooled_pB(u) = max(0, sum_a Lambda_a own_a(u), sum_a Lambda_a grp_a(u))          # hurdle.pooled_charge, mode "book"
    c_pB(u)      = max(charge(y(w), u), pooled_pB(u))                                 # hurdle.step_charge

Groups are the declared groups (one group when none are declared).

**The floor margin.** `K = 1.35`, a constant (`crash_floor.FLOOR_MARGIN`). Every floor `f_a` (section 2: declared, the
default 0.06, or the hard minimum 0.048, whatever its source) is read at `K f_a` (`crash_floor.rule_floor(f_a)` =
`read_floor(f_a, K)`). The guard below never changes K.

**A, pB with the group rates floored at the read floor.**

    pooled_A(u)  = max(0, sum_a Lambda_a own_a(u), sum_a Lambda_a max(grp_a(u), K f_a))
    c_A(u)       = max(charge(y(w), u), pooled_A(u))

**UB, the history's upper bound** (`crash_floor.separate_upper`, beta = 0.05, on `y_c(w)`, per `u`). With `n` the
steps of `y_c`, `N` its events below `-u`, `s` and `sd` their mean and sample sd, `P` the sum of `y_c` above `u`:

    UB(u) = 0                                                         if N = 0 or n = 0
    UB(u) = max(0, Garwood_upper(N, beta) / n * s_U - P / n)          otherwise
    s_U   = s + z_(1-beta) sd / sqrt(N)   (N >= 2);   s_U = s   (N = 1)

`Garwood_upper(N, beta)` is the exact one-sided (1 - beta) upper bound on a Poisson mean after N events.

**The charge.** Per step and threshold, `crash_floor.e_charge`:

    c(u) = max(c_pB(u), c_A(u), UB(u))                          # a floor never credits: c >= c_pB, always

The per-step charge replaces pB's in `hurdle.delta_by_stop` unchanged (open and realized charges, step by step); the
verdict is `hurdle.hurdled_z(z, delta, n, s) > bar` at the unhurdled bar, `delta_min = 0`. With K = 1 this is 7804's
E bit for bit; the charge is at least E's on every book (tested), so on any path Ek1.35 passes only where E passes.

**The validity guard** (`crash_floor.margin_record`, `check_guard`). Before a book is graded, the noise of its history's
risk estimate is bounded, with exactly the estimator and bound 7805's Ed used (`crash_floor.risk_noise`):

    q_t       = scale / rolling_sd_t(y(w))           # the rule's risk: hurdle_pool.roll_var's window 60 (crash_floor.rolling_sd)
    m_j       = mean of q over the 250-step block j  # blocks starting every 50 steps (NOISE_BLOCK 250)
    cv_point  = 1.4826 MAD(m_j) / median(m_j)
    n         = independent blocks (valid steps // 250);  df = 1.0 (n - 1)
    cv_upper  = 1.4 cv_point sqrt(df / chi2_ppf(0.05, df))  # one-sided 95% upper bound (NOISE_BETA 0.05, NOISE_EFF 1.0, NOISE_BIAS 1.4)

The book is **refused** (not graded, nothing clipped, nothing credited) when cv_upper > `GUARD_CV_MAX = 0.5046`, when
cv_upper is NaN or infinite, when the history has fewer than two independent blocks, or when the book has no risk.
Otherwise it is graded with K = 1.35, as above. `GUARD_CV_MAX` is the 95th percentile of cv_upper over the books 7805
graded in the noisiest world this claim covers, GARCH at premium 0.192 (pre-registered before the values were seen;
section 5.6: why not the maximum, the derivation and the exact value). A refusal says the history's noise is outside
the range lockrun has validated, gives cv_upper and the threshold, and offers only what the rule accepts
(`crash_floor.REMEDIES`): a longer history, or hedging the book's common-crash exposure (none when the book has no risk).
The window, the margin and the bound are the rule's, never offered. `margin_record` (what a ledger holds) carries the
rule, k (1.35, or none when refused), the threshold, the estimator, window, block, bound and its parameters, cv_point,
cv_upper, the blocks and df, and the refusal's text and remedies; it is recomputable from the history.

Not in the rule: Ed (section 5.4), Ek1.15, Ek1.25, E99 (beta = 0.01), E2 (the joint bound), E+D, A alone. A book is
refused only by the guard.

## 2. Floors, the default and the declaration rules (`lockrun/crash_floor.py`)

- **Unit.** An asset's own risk units a step, daily.
- **Default.** `DEFAULT_FLOOR = 0.06` on every asset when risk declares nothing, or before a valid declaration
  (read at 1.35 x: 0.081).
- **Hard minimum.** `HARD_MIN = 0.048`: a declared floor below it needs ledgered evidence for its group.
- **Declaration.** A K_risk-signed `crash_declaration` (domain `lockrun-crash-declaration-v1`), per group its assets,
  floor and evidence. It governs only the `holdout_access` records after it in the ledger. Unsigned, tampered,
  another key's or another holdout's: refused, listed, silence stays. What risk declares is the premium it believes;
  the margin is the rule's, never risk's to apply.
- **A change starts a new trial family; N counts every opening of every family and is never reset.** The same
  declaration again is the same family.
- **Evidence** (`crash_evidence`, domain `lockrun-crash-evidence-v1`): the source, the data's sha256, at least
  `MIN_EVIDENCE_STEPS = 10,000` steps, the normalization `rolling_mad_60_warmup_20`, each asset's tail statistics
  beyond `EVIDENCE_U = 4`, and the bound (the largest asset's `joint_upper`: no pooling across assets). The bound is
  recomputed; a floor may not go below it.
- **Cause release.** The researcher learns that the crash charge decided an opening only through a K_risk-signed
  `cause_release` naming that opening.

## 3. Daily only

`crash_floor.check_e_step`: the rule refuses any holdout whose step is not daily (median spacing of the periods: under
20 h intraday, 20 h to 96 h daily, longer weekly or longer, fewer than two periods unknown). The refusal says it is a
calibration gap, not a verdict on the strategy. The floors, the margin, the hard minimum and the evidence minimum are
calibrated at the daily step only (T = 250 a year); a per-frequency restatement is an open item (HURDLE_EXPLORATION_7802 11.4).

## 4. The rejection explanation (`crash_floor.explain_rejection`, `rejection_lines`)

Reporting only, no new statistic. A trial gets one when it clears the bar under pB's delta and not under the rule's. It
holds the edge in t, both charges (in t and a step), what binds (the floor read at 1.35 x and its source, or the history's
95% bound), the bound's excess over the estimate and the events behind it, the charge the trial would pass at, and what
would pass: hedge the common factor; a longer history if the bound binds; a declaration or evidence if the default or
the hard minimum binds. The CRO's report holds all of it; the researcher's holds only what the history and the
declaration fix before the opening, the rest after a signed `cause_release`. Both print the floor as declared and as
read at 1.35 x. A book the guard refuses gets the guard's refusal (section 1), not this explanation.

## 5. What this rule claims, and what it does not

### 5.1 The claim

**Size is at most alpha, at 0.045, 0.045/5 and 0.045/20, for every strategy of 7802's sets, on the books the guard
admits, whenever the floor in force for every asset (a declaration with evidence, a declaration at or above the hard
minimum, or the default 0.06 when risk is silent) is at least the true per-asset premium of the crashes, inside the
measured envelope below and nowhere else:**

| condition | covered (measured) | not covered |
|--|--|--|
| per-asset premium p·c a step | 0.048 to 0.384 (measured at 0.048, 0.096, 0.192, 0.384) | above 0.384 |
| universe size m | 50 and 500 at every premium; 10 at 0.048 | 10 above 0.048 |
| history | 10T (2,500 daily steps), i.i.d. returns; 5T and GARCH(1,1) market volatility at m = 500, premium 0.096 and 0.192; 40T at m = 50, premium 0.048 (7804) | 5T or GARCH at m below 500 or premium above 0.192; histories under 5T; GARCH and 5T together |
| crashes | one common rare crash (p = 0.001 a step) or a frequent one (p = 0.004, u-com), skew worlds; 7804's worlds by dominance (5.2) | other crash structures |
| step | daily | anything else (refused, section 3) |
| the history's risk-estimate noise | cv_upper at most `GUARD_CV_MAX` = 0.5046 (the 95th percentile of the GARCH world at 0.192) | above it: refused by the guard (section 1), never graded |

The guard bounds one condition, the noise, from the history; the others in this table the rule does not observe. A book
from a world outside the table whose history's noise is inside the guard's range is graded, and the claim says nothing
about it (section 5.6).

Between the measured premiums the claim interpolates: in every margin and world measured, size with a floor at the
premium grows with the premium (E: 0.58, 2.64, 17.7, 43.5 alpha at /20, m = 500), and Ek1.35 is below alpha at all four
points with its largest point 0.09 alpha. A floor above the premium is covered by the cell at the premium: a higher floor
raises the charge on every book, so it can only remove passes.

**What the claim does not say.**
- **A floor below the premium has no size claim.** The default 0.06 when risk is silent covers premiums up to 0.06 only;
  a declaration that understates the premium fails (table 5.3), whatever the history shows.
- **An understated floor is not rescued by the history.** One crash in the history does not protect it:
  at m = 500, premium 0.192, with the default 0.06, 60 of 305 paths with exactly one history crash pass at /20 (87 alpha,
  seed tag 7803). With two or more crashes no path passed (0 of 3,764 across four worlds, upper end 0.44 alpha pooled),
  and in the frequent-crash worlds (about ten crashes in the history) half the premium holds except at m = 500 /20
  (1.27 alpha [0.96, 1.64], boundary). That is information, not a claim: the count of crashes "of the size that carries
  the premium" is not something the rule observes.
- **Outside the table above**, nothing is claimed. The thinnest measured margin is the GARCH world at premium 0.192
  (0.36 alpha at /20, [0.20, 0.58]; the fixed 1.25 fails there at 2.38): the required margin grows with the noise of the
  rolling risk (about (1 + 2.5 c0) / 0.9 for a one-crash history, 1.39 for GARCH's c0 = 0.10 at a high premium), so
  GARCH at 0.384 is excluded on purpose, not by oversight.

### 5.2 The numbers behind it

**7805** (seed tag 7805, 330,000 paths, 16,500 units verified, 0 monotonicity violations; worst strategy per cell,
exact 95% intervals; every cell in the report's appendix). Ek1.35 in every cell where the floor is at least the premium
(1x at every premium, def0.06 at premium 0.048), 22 world-states x 3 levels = 66 cells: **all below alpha** (upper end of
the 95% interval below alpha).

| world (m, premium) | Ek1.35 at 1x, size / alpha at 0.045 · /5 · /20 | E at 1x (no margin) |
|--|--|--|
| u500-com-rare 0.048 | 0.15 · 0.10 · 0.09 | 0.21 · 0.37 · 0.58 |
| u500-com-rare 0.096 / 0.192 / 0.384 | 0.06 · 0.04 · 0.04 / 0.02 · 0.02 · 0.04 / 0.00 · 0.01 · 0.02 | /20: **2.64†**, **17.7†**, **43.5†** |
| u500-com-rare-g (GARCH) 0.096 / 0.192 | 0.06 · 0.06 · 0.09 / 0.03 · 0.11 · **0.36** [0.20, 0.58] | /20: **11.0†**, **36.3†** |
| u500-com-rare-L5 (5T history) 0.096 / 0.192 | 0.11 · 0.08 · 0.04 / 0.05 · 0.03 · 0.04 | /20: **11.1†**, **31.0†** |
| u50-com-rare 0.048 / 0.096 / 0.192 / 0.384 | 0.15 · 0.11 · 0.09 / 0.05 · 0.06 · 0.09 / 0.03 · 0.01 · 0.02 / 0.00 · 0.01 · 0.02 | /20 at 0.384: **4.93†** |
| u500-com, u50-com, u10-com (p = 0.004) 0.048 | worst 0.30 · 0.22 · 0.20 | worst 0.31 · 0.23 · 0.36 |
| skew-rare 0.048 | 0.32 · 0.33 · 0.31 [0.13, 0.64] | 0.43 (0.045/5) |

† the interval's lower end is above alpha. Ek1.35 at def0.06 in the premium-0.048 worlds: worst 0.31 alpha.

**7804** (seed tag 7804, 600,000 paths): E held at 1x, def0.06 and H0.048 in all 15 null groups (worst 0.60 alpha),
including mixed50, skew-decade, skew-jumps, garch-skew, the crash-free u-ind worlds, u50-com-freq and u50-com-L40, and the
short-group harvester (never above 0.89 alpha). Ek1.35's charge is at least E's on every book, so on those paths it passes
only where E passed: those cells hold for Ek1.35 by dominance (in 7805 the ordering Ek1.35 <= Ek1.25 <= Ek1.15 <= E <= pB
held in all 1,008 aggregate cells: every strategy, state and level of every group). 7703 measures them directly.

### 5.3 The CRO's inflation table (understated floors, 7805, Ek1.35, the worst strategy: "all" in every failing cell)

What a CRO reads when risk's declaration, or silence, sits below the true premium. Ratio = the floor in force over the
true premium (before the 1.35 reading). 20,000 paths a cell (skew-rare 10,000).

| ratio | world | m | premium | size / alpha at 0.045 · /5 · /20 | /20 exact 95% |
|--|--|--|--|--|--|
| 0.625 (silent, 0.06) | u500-com-rare | 500 | 0.096 | 1.56 · 7.40 · 27.6 | [26.1, 29.1] |
| 0.625 (silent) | u50-com-rare | 50 | 0.096 | 0.65 · 1.65 · 3.47 | [2.95, 4.05] |
| 0.625 (silent) | GARCH | 500 | 0.096 | 1.48 · 7.04 · 26.8 | [25.3, 28.3] |
| 0.625 (silent) | 5T history | 500 | 0.096 | 5.50 · 26.1 · 97.3 | [94.8, 99.9] |
| 0.5 (risk declares half) | u500-com-rare | 500 | 0.048 · 0.096 · 0.192 · 0.384 | /20: 31.2 · 32.6 · 50.6 · 82.4 | all lower ends > 29 |
| 0.5 | u50-com-rare | 50 | 0.048 · 0.096 · 0.192 · 0.384 | /20: 2.78 · 17.2 · 32.2 · 32.3 | all lower ends > 2.3 |
| 0.5 | GARCH / 5T | 500 | 0.096 · 0.192 | /20: 32.5 · 58.9 / 116.0 · 115.2 | |
| 0.5 | u500-com (p = 0.004, history shows ~10 crashes) | 500 | 0.048 | 0.31 · 0.43 · 1.27 | [0.96, 1.64] |
| 0.5 | u50-com, u10-com, skew-rare | | 0.048 | at most 0.40 | below |
| 0.312 (silent) | u500-com-rare · GARCH · 5T | 500 | 0.192 | /20: 51.0 · 59.2 · 116.7 | |
| 0.312 (silent) | u50-com-rare | 50 | 0.192 | 1.66 · 8.28 · 33.1 | [31.5, 34.8] |
| 0.156 (silent) | u500-com-rare · u50-com-rare | 500 · 50 | 0.384 | /20: 82.7 · 32.9 | |

In words: understatement by a factor 1.6 or more fails at every m measured; the default 0.06 protects no premium above
0.06; at the 0.048 premium half the premium is caught only where the history carries frequent crashes. The ratio 0.5 at
premium 0.048 (a floor of 0.024) is not reachable without evidence: the hard minimum raises it to 0.048.

### 5.4 The rejected alternative: Ed (k derived per book, refused when too noisy)

**Rejected by the owner on 6 December 2026; not frozen, and gone from the code** (`hurdle_pool_v3` refuses the family; 7805
ran it at code commit b0487c4). Why: the pre-registered 7805 criterion picks the fixed k when it holds everywhere, which
Ek1.35 does; Ed's margin buys nothing measured and costs the refusals and the power below; and its refusal offered a
remedy the rule does not accept (a different window). Its noise estimator and bound survive, unchanged, only as the
validity guard of section 1, which never changes k.

Ed read every floor at `k = max(1.25, 1 + 3.5 cv_upper)`, cv_upper a one-sided 95% upper bound on the history's own
rolling-risk noise, and refused the book when cv_upper was above 0.4. In 7805 it also held
in all 66 cells (worst 0.30 alpha, skew-rare at 0.045; in GARCH at 0.192 0.01 alpha against Ek1.35's 0.36), and it holds
on the graded books alone (worst 0.31 alpha), so its size does not come from refusals. Its costs:
- **Refusals** (7805, share of trials): 4 to 6% on i.i.d. 10T histories; 16 to 17% with GARCH volatility; 24 to 25% on 5T
  histories; and for diversified books exposed to a frequent common crash ("all" in u-com) 61 to 78% (on a 40T history
  still 72.5%, seed 7803; hedged books 0%). Refused is not failed: the researcher gets "too noisy to grade".
- **Power** at 1x against E: `single` -2.1 (u50-com) and -2.5 (skew-rare) points, `long` -3.2, more than the two points the
  7805 criterion reports as a cost; `ls_all` and `pair` unchanged. Ek1.35 loses at most 0.6.
- Median k 1.5 (i.i.d.), 1.65 (5T), 1.9 (GARCH); 2.1 for the refused-prone diversified books in u-com.

Ed would have bought margin in untested noisier worlds (GARCH at higher premiums) at those costs. The guard takes a
different position: it grades nothing outside the noise 7805 measured, and refuses only there (section 5.6).

### 5.5 Power (7805, pass rate at 0.045, premium 0.048, floor at 1x unless stated; 10,000 paths a strategy)

| world, strategy | none | pB | E | **Ek1.35** | Ek1.35 silent (def0.06) | Ed |
|--|--|--|--|--|--|--|
| u50-com, all (unhedged common crash) | 72.9 | 46.4 | 1.5 | **1.0** | 0.3 | 0.1 (72% refused) |
| u50-com, ls_all (hedged) | 48.1 | 45.1 | 43.5 | **43.5** | 43.5 | 43.5 |
| u50-com, single | 44.4 | 35.6 | 27.9 | **27.6** | 27.1 | 25.8 |
| skew-rare, long | 49.1 | 30.6 | 17.5 | **16.9** | 15.6 | 14.3 |
| skew-rare, pair | 47.9 | 30.0 | 29.1 | **29.1** | 29.1 | 29.1 |
| skew-rare, single | 42.7 | 33.6 | 27.1 | **26.8** | 26.1 | 24.6 |

Accepted by decision (4 Dec): unhedged common-crash exposure the history cannot price does not pass. Crash-free groups
need ledgered evidence (7804: u50-none "all" 43.1% declared with evidence, 0.0% silent). These numbers count every trial;
section 5.6 gives the rule's own, on the trials its guard admits.

### 5.6 The guard on 7805's books: the threshold and what it refuses

**The rule, pre-registered** (the owner, 6 December 2026; `tools/redteam/scratch/h7805-guard-prereg.md`, commit 44e373c,
made before any value of the world was regenerated). The maximum over every book would be set by the rarest outliers
(5T crash histories) and would admit a whole world whose typical book is that noisy, which 7805 never tested. So:
`GUARD_CV_MAX` = the 95th percentile (`numpy.quantile`, linear) of cv_upper over the graded trials of the noisiest
covered world, `u500-com-rare-c192-g` (GARCH(1,1) market volatility, m = 500, premium 0.192, 10T history). A trial is one
strategy's grading on one path; its value is the largest cv_upper over the books it used, which is what the guard refuses
on. The percentile is never moved after the values are seen.

**Derivation** (`tools/redteam/scratch/h7805_cvregen.py`, `h7805_guard_threshold.py`; read-only on the run). 7805's records
hold no per-book noise, so every book 7805 graded was rebuilt from the seed-7805 streams exactly as the task drew them
(the same generator calls, the same graded and used-book logic, no grading), and its cv_upper computed. Every one of the
16,500 units was checked against 7805's own record: its graded trials per strategy, and Ed's refused trials (cv_upper above
0.4 on any book used). **0 mismatches**: in every unit the graded trials per strategy equal the record, and so does Ed's refused count (per
group exactly the record's: 20,480 in u500-com-rare-c192-g, 39,778 in u500-com, ...; all 18 groups in the results file).

**GUARD_CV_MAX = 0.5046338659282755** (120,000 graded trials in the world). For the record, the maximum over all
2,020,000 trials, the threshold this rule replaced, would have been 2.6231 (2.6231233301342334) (lucky1 in u500-com-rare-c192-L5-null/00509, a 5T history). Results:
`tools/redteam/scratch/results/h7805-guard-threshold.json` (sha256 `9320b69626937899b2ee6b9f0de9e2a0c4f536ab79f4668b4b453ae7ff51d2fa`); 7805's `results/SHA256SUMS`
`0044e6e020f07400e39c4286eb91bc109343396925cebc513bb2142c1bef226e`; the rebuilt unit files `d41c3f72febe73e9d2092efe2d0f38d70e21fb2287e8dec70cd4d614fed744fd` (sha256 over the
files in config order).

**What the guard refuses in 7805, per covered world** (trials refused at the threshold, and the rate):

| world | trials | refused | rate | cv_upper median · 99th pct · max |
|--|--:|--:|--:|--|
| u500-com-rare | 120,000 | 961 | 0.80% | 0.147 · 0.490 · 0.930 |
| u500-com-rare-c96 | 120,000 | 1,398 | 1.17% | 0.148 · 0.514 · 0.976 |
| u500-com-rare-c192 | 120,000 | 1,748 | 1.46% | 0.148 · 0.528 · 0.962 |
| u500-com-rare-c384 | 120,000 | 1,904 | 1.59% | 0.148 · 0.535 · 0.991 |
| u500-com-rare-c96-g | 120,000 | 5,118 | 4.26% | 0.273 · 0.599 · 1.023 |
| u500-com-rare-c192-g | 120,000 | 6,000 | 5.00% | 0.275 · 0.613 · 1.101 |
| u500-com-rare-c96-L5 | 120,000 | 21,365 | **17.80%** | 0.229 · 1.202 · 2.251 |
| u500-com-rare-c192-L5 | 120,000 | 21,961 | **18.30%** | 0.231 · 1.235 · 2.623 |
| u50-com-rare | 120,000 | 963 | 0.80% | 0.148 · 0.491 · 0.939 |
| u50-com-rare-c96 | 120,000 | 1,281 | 1.07% | 0.147 · 0.508 · 1.003 |
| u50-com-rare-c192 | 120,000 | 1,703 | 1.42% | 0.148 · 0.530 · 0.982 |
| u50-com-rare-c384 | 120,000 | 1,907 | 1.59% | 0.148 · 0.535 · 1.029 |
| u500-com | 120,000 | 21,787 | **18.16%** | 0.326 · 0.912 · 1.567 |
| u50-com | 120,000 | 20,223 | **16.85%** | 0.324 · 0.839 · 1.583 |
| u10-com | 120,000 | 17,206 | **14.34%** | 0.322 · 0.740 · 1.363 |
| skew-rare | 160,000 | 160 | 0.10% | 0.206 · 0.413 · 0.697 |
| u50-com-power (power) | 30,000 | 5,175 | **17.25%** | 0.237 · 0.896 · 1.326 |
| skew-rare-power (power) | 30,000 | 56 | 0.19% | 0.203 · 0.438 · 0.684 |

**Six groups are refused above 10%, said plainly.** The conditions are the history's length, the crashes in it and the
book's exposure to them (every 7805 world has a 10T history, 2,500 daily steps, except the two L5 worlds' 5T, 1,250):
- **The frequent common crash** (u500-com 18.16%, u50-com 16.85%, u10-com 14.34%; and u50-com-power 17.25%). Every refused
  trial's history holds 5 or more crashes (u500-com: 21,755 of 21,787 at 6 or more, 32 at 5), but so do most graded ones
  (90,265 of 98,213 at 6 or more): the refusals are the books exposed to the crash. The long diversified book "all" is
  refused in 59.2% (u500-com), 51.2% (u50-com), 36.7% (u10-com) of trials, lucky5 and sharpe5 in 23 to 24%,
  pick1000 in 2.2%, `single` and `lucky1` in 0.3%, the hedged `ls_all` (power) in 0.0%. The remedy the refusal offers,
  hedging the common-crash exposure, is the one these numbers point to.
- **The 5T history** (u500-com-rare-c96-L5 17.80%, -c192-L5 18.30%; m = 500, premiums 0.096 and 0.192), every strategy
  alike (17.3 to 19.1%). A 5T history has five independent blocks (df 4), so its upper bound is wide, and the refused
  histories hold the rare crash two or more times (c192-L5: 21,090 of 21,961 refused trials at two or more crashes, 871 at
  one or none; of the graded trials 21,318 of 98,039 at two or more). The remedy the refusal offers is the longer history:
  in the 10T worlds at the same premiums the guard refuses 1.2 and 1.5%.

Those books are refused, not graded; the claim (5.1) is about the books the guard admits, and the percentile was not
moved.

**Ek1.35 on the graded trials only** (`tools/redteam/scratch/h7805_regrade.py`: every unit holding a refused trial regraded
from the seed-7805 streams with Ek1.35 alone, each checked against 7805's record, hits and graded counts, and against the
rebuilt cv_upper trial by trial; 11,227 of 16,500 units, 0 mismatches; their files sha256 `e9b6c22d2957c1dc428a165f341204cffb97f223c755e3832b3b936396ff0dea` (name order), the reduction `tools/redteam/scratch/h7805_graded.py`, results `tools/redteam/scratch/results/h7805-graded.json` (sha256 `470e2d0be9ea92274f97e83146c416f1a2a4aafe4f8b9a5ba2d2a3016786cc85`)). Size, every covered cell (floor at least the premium), worst
strategy, exact 95% intervals:

| world (premium) | 1x: size / alpha at 0.045 · /5 · /20 | /20 exact 95% | def0.06 worst (premium 0.048) | graded / trials, worst strategy at /20 |
|--|--|--|--|--|
| u500-com-rare (0.048) | 0.15 · 0.10 · 0.09 | [0.02, 0.23] | 0.07 (upper 0.20) | 4 hits in 19,768 (lucky5) |
| u500-com-rare-c96 (0.096) | 0.06 · 0.04 · 0.04 | [0.01, 0.16] | — | 2 hits in 19,859 (single) |
| u500-com-rare-c192 (0.192) | 0.02 · 0.02 · 0.05 | [0.01, 0.16] | — | 2 hits in 19,662 (lucky1) |
| u500-com-rare-c384 (0.384) | 0.00 · 0.01 · 0.02 | [0.00, 0.13] | — | 1 hits in 19,607 (lucky5) |
| u500-com-rare-c96-g (0.096) | 0.06 · 0.06 · 0.09 | [0.03, 0.24] | — | 4 hits in 19,118 (lucky1) |
| u500-com-rare-c192-g (0.192) | 0.04 · 0.11 · 0.37 | [0.21, 0.61] | — | 16 hits in 18,992 (all) |
| u500-com-rare-c96-L5 (0.096) | 0.13 · 0.10 · 0.05 | [0.01, 0.20] | — | 2 hits in 16,347 (lucky5) |
| u500-com-rare-c192-L5 (0.192) | 0.06 · 0.04 · 0.05 | [0.01, 0.20] | — | 2 hits in 16,227 (lucky1) |
| u50-com-rare (0.048) | 0.15 · 0.11 · 0.09 | [0.02, 0.23] | 0.09 (upper 0.23) | 4 hits in 19,902 (lucky1) |
| u50-com-rare-c96 (0.096) | 0.05 · 0.06 · 0.09 | [0.02, 0.23] | — | 4 hits in 19,808 (lucky1) |
| u50-com-rare-c192 (0.192) | 0.03 · 0.01 · 0.02 | [0.00, 0.13] | — | 1 hits in 19,694 (lucky1) |
| u50-com-rare-c384 (0.384) | 0.00 · 0.01 · 0.02 | [0.00, 0.13] | — | 1 hits in 19,740 (single) |
| u500-com (0.048) | 0.30 · 0.22 · 0.18 | [0.08, 0.35] | 0.18 (upper 0.35) | 8 hits in 19,933 (single) |
| u50-com (0.048) | 0.26 · 0.21 · 0.18 | [0.08, 0.35] | 0.16 (upper 0.32) | 8 hits in 19,938 (lucky1) |
| u10-com (0.048) | 0.28 · 0.20 · 0.20 | [0.09, 0.38] | 0.16 (upper 0.32) | 9 hits in 19,937 (lucky1) |
| skew-rare (0.048) | 0.32 · 0.33 · 0.31 | [0.13, 0.64] | 0.22 (upper 0.52) | 7 hits in 9,998 (lucky1) |

**All 66 covered cells below alpha** on the graded trials (upper end of the exact 95% interval below alpha; 0 boundary or above). The thinnest is again the GARCH world at 0.192, /20: 0.37 alpha [0.21, 0.61] (0.36 [0.20, 0.58] on every trial). Removing the refused trials removes hits with them; the largest rise of the worst strategy's rate in any covered cell is 0.02 alpha (5T at premium 0.096, level 0.045), and none crosses alpha.

Power on the graded trials (pass rate at 0.045, Ek1.35 at 1x; refused trials neither pass nor count):

| world, strategy | refused | Ek1.35 on graded | Ek1.35, refused counted as no pass | pB (every trial) |
|--|--:|--:|--:|--:|
| u50-com, all | 51.5% | 1.8 [1.5, 2.3] | 0.9 | 46.4 |
| u50-com, ls_all | 0.0% | 43.5 [42.6, 44.5] | 43.5 | 45.1 |
| u50-com, single | 0.3% | 27.6 [26.8, 28.5] | 27.6 | 35.6 |
| skew-rare, long | 0.3% | 16.9 [16.2, 17.7] | 16.9 | 30.6 |
| skew-rare, pair | 0.0% | 29.0 [28.2, 30.0] | 29.0 | 30.0 |
| skew-rare, single | 0.3% | 26.8 [25.9, 27.6] | 26.7 | 33.6 |

A refused trial is not a pass: the rule's power is the third column. The guard costs `single`, `long` and `pair` at most 0.1 point; the unhedged diversified `all` in u50-com (refused 51.5%) passes 0.9% of all trials (1.8% of the graded), against 1.0% for Ek1.35 without the guard; the hedged `ls_all` is untouched.

**What the guard does not do.** It does not observe the claim's other conditions: the premium, the universe size, the crash structure and the history
length are not checked, and a book from a world outside table 5.1 whose noise is inside the guard's range is graded, with
no claim. It refuses, by construction, 5% of the books of the very world that set it (GARCH at 0.192), all of whose books
Ek1.35 held in 7805: the price of an envelope the run measured rather than the rarest book it drew. It does not rescue an
understated floor (5.1, 5.3): it bounds noise, not the premium. And cv_upper is itself an estimate from the history: a
book near the threshold may be admitted on one history and refused on a longer one of the same strategy.

## 6. Before this can be frozen

Done on 6 December 2026 (commits in section 7), each test-first:

1. **The owner's choice of rule:** Ek1.35 with the validity guard; Ed rejected (the decision above).
2. **The rule in code:** `crash_floor.FLOOR_MARGIN = 1.35`, `rule_floor`, `RULE`, the guard (`GUARD_CV_MAX`,
   `check_guard`, `GuardRefused`, `REMEDIES`, `refusal_text`, `margin_record`); Ed's names removed. The family `rule` of
   `hurdle_pool_v3` is Ek1.35 plus the guard: a book the guard admits is charged exactly what Ek1.35 charges (tested).
3. **The CRO report:** `crash_floor.MEASURED` holds 7805's 48 records of the rule's family (Ek1.35 at 1x, def0.06 and 0.5x
   in every null world; each pinned to the run's file by a test) and the report reads only those (`RULE_FAMILY`); it
   prints each floor as declared and as read at 1.35 x; the rejection explanation prints the factor and the read floor.
4. **The confirmatory task:** `hurdle_pool_v3` declares confirmatory mode; each unit re-runs the seed guard (7703 only in
   confirmatory mode, and only with the rule frozen); a confirmatory config names the family `rule`, `crash_floor.RULE`
   exactly, pB and E at 1x only, and lists exactly the acceptance cells the task derives (the rule's states whose floor
   is at least the true premium on every asset; never 0.5x), so its hash pins them; the record counts both paired checks
   (`viol`: no candidate pass without a pB pass; `viol_pair`: no rule pass without an E pass at the same state).
5. **The freeze must pin `lockrun/crash_floor.py`** as well as `lockrun/hurdle.py` (`seeds.RULE_FILES`): the margin and the
   guard are the rule's.
6. **Launcher** (found in 7805): the login resume runs with ProcessType Interactive, and a run or worker that finds itself
   scheduled in the background refuses with a message; the job is unloaded from launchd (bootout) on completion, on stop
   and before an agent is installed. 7805's stale job was unloaded on this Mac.
7. **Every refusal names only what the rule accepts** (a test): the "different window" suggestion is gone everywhere.

Open:

8. **The owner's approval** of this text; then `docs/HURDLE_FROZEN.json` pinning `lockrun/hurdle.py` and
   `lockrun/crash_floor.py` at the hashes of section 7.
9. **Wiring.** `crash_floor` is called by nothing in the service yet.
10. **7703** (`docs/HURDLE_E_7703_PLAN.md`): its config and code pin approved, then started by hand.

## 7. Pins (sha256)

| what | sha256 |
|--|--|
| `lockrun/hurdle.py` (commit 1fcb9be) | `d4fac42b1f069ed5b8cb6ed4232314e4ca8daa22c1bfb30fff88b22a88c08928` |
| `lockrun/crash_floor.py` (commit 1fcb9be) | `0fd2bd38d3f6d71cf8118ed69944d0d756505584e7a97e4ebf98f5913edaed9d` |
| `tools/redteam/hurdle_pool_v3.py` (commit 1fcb9be) | `9a5b3833975c47467d09ea91bb5efca9a090b528c195764f680aabd25b0a3cfe` |
| `tools/redteam/scratch/results/h7805-guard-threshold.json` (the guard's derivation) | `9320b69626937899b2ee6b9f0de9e2a0c4f536ab79f4668b4b453ae7ff51d2fa` |
| the rebuilt 7805 books (`out/redteam/h7805-cvregen`, 16,500 files, method in section 5.6) | `d41c3f72febe73e9d2092efe2d0f38d70e21fb2287e8dec70cd4d614fed744fd` |
| the threshold's pre-registration, `tools/redteam/scratch/h7805-guard-prereg.md` (commit 44e373c) | `3934a4a90f9d22246bdc00fa73334c3825e826222027e3a30c907d6adbb45598` |
| 7805 config (file) | `e78ffce007eca1f5e5d2f09b43cfc88a84b0e346f119de46613e2e8832faa736` |
| 7805 config hash | `00ee1ec10f72c3c881508ba6dc5fc0a02fea45669643697ef582fd1bbea974df` |
| 7805 code hash (23 files; commit b0487c4 = 92a5d31 for these files) | `c21661b42bb84fb180877b567b50911af7562816f819115f9b4aa95a57aff876` |
| 7805 `results/SHA256SUMS` | `0044e6e020f07400e39c4286eb91bc109343396925cebc513bb2142c1bef226e` |
| 7805 `manifest.json` | `bf8bd4feee545f7a3392ad63f362fdbdcc127e07e65aef24f7812a0174c2087b` |
| 7804 config (file) | `f813b691d0c09096957b025d341f19fff3a8518199faf6de059221bd2bfd9464` |
| 7804 config hash | `6aefc06cfa1a34c2e22e2235328ff6f2cb378985843748c1d49ba46dcdffb9a4` |
| 7804 code hash (23 files, commit e2da3c5) | `bd0aa84dc3f11b58a6a0f0aca4feb21022c781be3d54b7cd998b4ba650b9bdbc` |
| 7804 `results/SHA256SUMS` | `14692095fbe67d0355fd5647229f5ba67a1f37d1363793cf18dc838820cfc76e` |
| 7804 `manifest.json` | `dfcf639ea67538b975ba0408c95316d3cb186bfda6af08de2d16ea26f2d87ea7` |

Any change to `lockrun/hurdle.py` or `lockrun/crash_floor.py` after approval is a new draft. Approval is recorded in a separate file, never in this one, so these hashes stay valid.
