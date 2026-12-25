# Changelog — `cs470-engine`

What shipped in the engine, reverse-chronological.

This file starts at **0.8.0**. Versions 0.2 – 0.7.0 predate it and are not
reconstructed here: their record is the annotated tags (`git tag -l`, `v0.2` →
`v0.7.0`, one per release) and, in far more detail, the **`CHANGELOG.md` of the
`CS_470_Redesign` repo** — which is the fuller history, because the engine has
always been changed in service of a worksheet and the *why* lives next to the
worksheet. Read that one first. This file exists so an engine-only checkout is
not silent about what it is.

**The engine is consumed by two repos** (`CS_470_Redesign` for authoring, the
`pl-cs498hs` workspace image for deployment). A release is only real once it is
tagged AND baked into the image — see the redesign repo's `CLAUDE.md` §3.

---

## 0.14.0 — released 2026-12-25

The four entries below marked *Unreleased* ship here: the per-player best-response underline, two docstring
corrections, and the balanced-outcome solver. Only the underline changes a figure (13 best-response states of worksheet
2.1). Worksheet 2.1 pins this version; every other worksheet keeps its earlier pin.

## Unreleased — one best-response underline per player (2026-11-18)

### Fixed
- **`draw_payoff_matrix(highlight="best_response")` drew ONE underline under the whole payoff pair** whenever either
  player was best-responding in a cell, although its docstring promised "each player's weak best-response payoff".
  Worksheet 2.1 asks students to find the cells "both players mark", which that figure could not show (L2 red team,
  2026-11-17, four reviewers; Hari's yes to the engine change, 2026-11-18). Each mark is now a `_PayoffUnderline`
  placed at DRAW time under the ink of its own number: the row player's under the first number, the column
  player's under the second, so a cell both players mark carries two. The number's ink extent comes from glyph
  outlines (`TextPath`) in points and is scaled by the renderer's points-to-pixels; prefix advance widths were tried
  first and overshoot, since a mathtext box is wider than its ink. The underline is left out of layout, so no saved
  extent moves.
- **Blast radius, measured:** `tests/render_regression.py` over the six sheets that draw payoff matrices (2.1, 2.2,
  5.1, 11.2, 12.1, 12.2), baseline captured from `945abbd` before the edit, `PYTHONHASHSEED` pinned on both sides and
  a free pair agreeing: **13 of 461 figures changed, all 2.1 best-response states**; 448 byte-identical. No question
  figure uses the overlay.
- **New gate:** `tests/test_payoff_underline.py` measures each mark against the rendered ink of its own number at
  100, 200 and 274 dpi, checks the marks are per player, and carries a red case (the old full-width line is
  rejected).
- **Tagged and imaged** as `v0.14.0` (2026-12-25), after the term, with 2.1's deploy.

## Unreleased — docstring correction (2026-10-15)

### Fixed
- **`alpha_naive_lsq` IS a biased estimator; the 2026-09-12 entry below said it was not.** That entry read
  the fit's 2.998–2.999 on the exact stationary pmf as *"not a biased estimator — it is undone by finite
  samples only"*. The 2.999 is a property of where the pmf's support is cut (2.85 with the cut at k ≤ 200);
  on samples drawn from the exact law the fit levels off near 2.3 at `k_min = 5` (1.94 with 4×10^5 draws,
  2.32 with 4×10^10) and never approaches 3, because empty bins are dropped and one-page bins sit on a floor
  above the line. Found by the CS 470 L9 red team; both docstrings (`alpha_naive_lsq`,
  `ek_stationary_indegree`) corrected. `ek_stationary_indegree` also now says that at p = ½ it is
  `4/((k+1)(k+2)(k+3))`, and that E&K §18.7's `2(k+1)^-3` is the book's approximation of it. Docstrings
  only: no behavior changes, no tag. Re-derivation: `CS_470_Redesign/scripts/verify_l9_redteam.py`.

## Unreleased — docstring correction (2026-09-12)

### Fixed
- **`alpha_naive_lsq`'s docstring quoted numbers its own function does not
  return.** It read *"1.93 at k_min=5 -> 0.88 at k_min=50 on the committed
  sample"*; MEASURED on that same committed sample the values are **1.9235** and
  **0.8974** — neither figure even a correct rounding, in the docstring of the
  function that produces them. Corrected, and the docstring now points at
  `scripts/derive_l9_new_keys.py` in the worksheets repo so the numbers are
  re-derived rather than quoted. ⚠ It also now states what this estimator is
  *not*: on the **exact** stationary law it reads 2.998–2.999 at every `k_min`
  from 1 to 200, so it is **not a biased estimator** — it is undone by finite
  samples only. (`alpha_mle`'s 2.570-exact-vs-2.561-sample gap is the opposite
  case: pure curvature, immune to sample size.)
- **DOCSTRING ONLY — no behaviour change, no new symbol, no tag.** Same defect
  class as the `CLAUDE.md` §1 correction made the same day: a number that was
  copied forward for months because nobody re-ran the function.

## [UNRELEASED] — the BALANCED-OUTCOME SOLVER: the engine could test balance, not solve for it

> **⚠ NOT TAGGED. The tag decision is Hari's** — see `CS_470_Redesign/DEBT.md` §18. Nothing else is
> waiting in the engine: the only commits after `v0.13.0` are two CHANGELOG corrections, so a tag
> cut for this would carry the solver **alone**, with nothing to share the image build, the
> image-sync and the repoints with.

**WHAT IT IS.** `solve_balanced(G)` and `balanced_values(G)` in `plot_style.py`, beside the
existing checkers. The engine has had `is_balanced` / `is_stable` / `best_outside_option` since
Lesson 5 was built; those **verify** a proposed outcome. Every chapter-12 exercise instead asks
*which node makes the most money*, which requires **solving** for the outcome — and that is why
L5's six-exercise bank yielded zero items.

**WHY THE OBVIOUS METHOD FAILS, measured.** Balance is a fixed point in which values set outside
options and outside options set values, so the tempting approach is to fix a matching and iterate.
It does not close: an **unmatched neighbor has value 0 and so offers an outside option of 1**, which
drives a pair past the no-deal bound, where `nash_bargaining_split` correctly returns `None`
(`nash_bargaining_split(0.6, 0.5) is None`). **THE MATCHING MUST BE SEARCHED JOINTLY WITH THE
VALUES.** So: enumerate matchings; for each, enumerate which neighbor supplies each node's best
outside option; under that guess the condition is **linear** and is solved **exactly over
`Fraction`** — keys read `1/3`, never `0.3333333333333333`.

**⭐ THE BOOK IS THE INDEPENDENT CHECK, and all five narrated results reproduce.**

| graph | solver | Easley & Kleinberg |
|---|---|---|
| four-node path | `(1/3, 2/3, 2/3, 1/3)` | Fig 12.8(b) |
| stem graph | `(1/4, 3/4, 1/2, 1/2)`, unique | Fig 12.9, *"the unique balanced outcome"* |
| three-node path | B gets `1` | p316, *"B ... gets the full one unit"* |
| five-node path | b, d get `1`; c gets `0` | p316, *"values of 1 to the off-center nodes"* |
| triangle | **no outcome** | p317, *"there is no stable outcome for the triangle"* |

**THE STABILITY FILTER IS NOT A STYLE CHOICE.** Balance constrains only the edges **in** the
matching, so `is_balanced(G, [], {})` is **vacuously True on every graph**, and a partial matching
leaving two adjacent nodes unmatched is balanced while they make `0 + 0 < 1` between them. A solver
filtering on balance alone reports the **all-zero outcome everywhere**. The book's remark that
*"every balanced outcome is stable"* proves only the part about nodes inside the matching and
silently assumes a **maximal** matching. **This is not a defect in `is_balanced`** — it implements
the book's definition of BALANCE faithfully and is **left byte-identical**, as is
`nash_bargaining_split`, whose `None` is the right answer for its own contract.

**⚠ THE TIE INVENTORY — the answer is usually NOT unique, and the API says so.** Three shapes occur
on graphs this small, and a **majority** of graphs are not keyable at all (measured: of 766
connected graphs on 4–5 nodes, **436 carry a continuum**, 87 have no stable outcome, 243 are fully
determined):

* **both unique** — four-node path, stem graph: everything is keyable;
* **matching non-unique, values determined** — three- and five-node paths (the five-node path has
  **three** matchings and **one** value set): key on the values, **never** on who exchanges with whom;
* **a CONTINUUM** — the four-cycle admits `(t, 1-t, t, 1-t)` for **every** `t`, all stable and all
  balanced. Confirmed by an independent brute force, not just by the solver's own report.

`balanced_values` **RAISES** in all three failing cases, so **an item cannot be keyed on a quantity
the mechanism does not determine**. ⚠ And the trap that flag exists to prevent: a continuum graph
reports **zero** point outcomes, so `outcomes` read alone says *"no balanced outcome exists"* and is
wrong. On K4-minus-an-edge, point outcomes and a continuum **coexist** and `node_values` looks like
a determined singleton — `determined` is the field to read.

**ADDITIVE, PROVEN TWO WAYS, tag-to-tag and seed-pinned.**
* **Code objects**: 203 pre-existing symbols across `plot_style`, `problems` and `link_analysis`
  fingerprinted under both trees — **203 identical, 6 added, 0 removed, 0 changed**. Red case:
  the same comparator on `v0.12.0 -> v0.13.0` correctly reports `PAYOFF_STYLE` and
  `_resolve_graph_annotations` as **changed**.
* **Deployed corpus**: 1,084 figures rendered under each tree — **1,084 identical, 0 changed,
  0 vanished, 0 added**. Red case: `v0.12.0 -> v0.13.0` on the same instrument reports **32 changed**,
  reproducing that cycle's known result. The two runs are told apart by a **tag-exclusive symbol**
  (`hasattr(plot_style, "solve_balanced")`), because `importlib.metadata.version` reads the
  **installed wheel** and reported `0.11.0` for all three source trees.
* **Invariant 8, both halves.** FREE pass first to DETECT: two unseeded runs of the *same* engine
  differ on **26 of 1,084** figures, in four of 12.1's concept cells (DEBT §15's family) — so a
  "differs" on those is never evidence. Then PINNED at `PYTHONHASHSEED=470` to COMPARE.

**`tests/test_balanced_outcomes.py`** — the five book fixtures, the tie inventory by name, and
eleven red cases including the vacuity trap, the `None` no-deal branch, the continuum, and an
independent grid search proving the answer is the **whole** answer. ⚠ **Mutation-tested**: dropping
the stability filter, hiding the continuum, perturbing the balance equation and letting
`balanced_values` return a guess are each caught. A fifth mutation — deleting the internal
argmax-consistency check — **survived**, because `is_balanced` rejects a wrong guess anyway; the
redundancy is now asserted explicitly rather than left as an untested branch.

**WHAT IT DOES NOT DO.** Per-edge stakes. Exercise 4(b) places **$2** on one edge and $10 on the
others; this model puts **$1 on every edge**, and a uniform $10 is only a rescale. That exercise is
**not authorable** without an edge-weighted generalization, which is not built here.

---


## [0.13.0] — 2026-09-07 — `PAYOFF_STYLE["cell_size_in"]` 1.15 → 1.45: the payoff string was wider than its cell

> **✅ CLOSED OUT 2026-09-07. TAGGED, IMAGED, SYNCED, REPOINTED, AND GATE 5 PASSED ON 2.1 AND 2.2**
> — Hari verified live in PL that the payoff matrices render clean at the new size. **5.1 is
> repointed and unverified**; its credit window opens **2026-09-30**, so its Gate 5 is not yet due.
>
> **⚠ THIS WAS AN ENGINE CYCLE AND THE IMAGE-SYNC STEP WAS REQUIRED** — Docker Hub → PL's own
> registry, a separate action from git-sync. Worth stating plainly because the last several deploys
> were **content** cycles on an existing pin, where image-sync is *not* run: the recent habit is
> the exception here, not the rule, and *"not found in the registry"* means the step was skipped,
> not that something is broken.
>
> Artifacts: engine `9ad086d` / `v0.13.0` · image digest `sha256:594ce013…` (local == registry) ·
> `pl-cs498hs` `12e406d` · pin census **13 × `v0.12.0` · 4 × `v0.11.1` · 4 × `v0.10.3` ·
> 3 × `v0.13.0` = 24 ✓** (re-measured from the live `info.json` files at close-out, not carried).
>
> **🔴 AND THE FIX IS HALF A FIX — see `CS_470_Redesign/DEBT.md` §16.** `cell_size_in` sizes the
> figure inside `_render_payoff_matrix`, which is the **question** path. A **concept cell** draws
> into an axes the engine already made at `FIGURE_STYLE["concept_figsize"]`, so the cell size never
> reaches it: **15 concept states still collide, byte-identically before and after.** On 2.2,
> `q_12`'s `run_pass` question figure is now clean while `concept_mixed_examples` above it still
> overlaps **2.4 × 18.0 px**. ⚠ **NOT "18 px" — `dy` SATURATES** at the text height for two
> texts sharing a baseline, so it ranks nothing; by AREA 2.2 is only **third**, at 2% of the worst
> (9.1 `concept_where_mass`, 2025 px²). **"The payoff collisions are fixed" is false as stated** — fixed on the
> shared-figure path, unfixed on the concept-cell path.

> **⚠ THIS RELEASE CARRIES TWO CODE CHANGES, NOT ONE.** The payoff fix below is
> what the cycle was cut for; the **undirected forwarding fix** (next section)
> had been deliberately parked as `[UNRELEASED]` on the stated grounds that it
> was *"not worth an engine cycle of its own for one figure."* A cycle is now
> happening anyway, so that reason expired and it ships here rather than
> accumulating as a second untagged delta. **It reaches no student on release
> day:** the only figure it changes is 10.1 `bipartite_pairs`, and 10.1 stays
> pinned to `v0.12.0` — the disagreement between the authoring tree and the
> deployed image becomes a **pin** question instead of a **tag** question, which
> is the strictly better place for it.
>
> ⇒ **Both changes are declared in the redesign repo's
> `scripts/payoff_release_check.py` `PREDICTED` table, and its `--diff` FAILS on
> any figure that moves outside them.** That is the acceptance for this release,
> because byte-identity is not available — see *Blast radius* below.

### Fixed — five payoff matrices in the course had colliding cell text, on three DEPLOYED sheets

At `cell_size_in = 1.15` the drawn payoff string overflows the cell it sits in
whenever the numbers are long. MEASURED in-container at retina, v0.12.0 engine:
`penalty_kick`'s cell is **94.9 px** and `$(0.58,\ {-}0.58)$` is **105.9 px**, so
the 11.0 px overlap is exactly that subtraction, not an estimate.

⚠ **IT WAS NEVER ONE FIGURE.** Measured over **all 29 `payoff_matrix` figures in
the course**, the baseline has **five** with colliding text, on **four sheets, all
deployed** — 2.1 `hawk_dove` (1), 2.2 `run_pass` (1), 2.2 `stag_hunt_weak` (2),
2.2 `penalty_kick` (2), 5.1 `ultimatum_payoff` (1). Only 2.2's three had ever been
measured; the other two were found by asking the question corpus-wide instead of
figure by figure.

> **🔴 RE-MEASURED AT RELEASE, 2026-09-07 — IT IS SIX FIGURES, NOT FIVE, AND
> THREE SHEETS, NOT FOUR.** The corpus sweep run against the shipping `v0.12.0`
> image (`scripts/payoff_release_check.py`, all 29 sheets, every shared figure)
> reports **31 payoff matrices** — 29 of them on deployed sheets, plus one each
> on 12.1 and 12.2, which have no assessment yet — and **six** with colliding
> text, in **eight** colliding pairs:
>
> | sheet | figure | pairs | worst overlap |
> |---|---|---|---|
> | 2.1 | `hawk_dove` | 1 | 1.9 × 0.6 px — `Hawk` / `Animal 1` |
> | 2.1 | **`hawk_dove_mild`** | 1 | 1.9 × 0.6 px — `Hawk` / `Animal 1` |
> | 2.2 | `penalty_kick` | 2 | 11.0 × 22.7 px |
> | 2.2 | `run_pass` | 1 | 3.7 × 18.0 px |
> | 2.2 | `stag_hunt_weak` | 2 | 18.0 × 3.5 px |
> | 5.1 | `ultimatum_payoff` | 1 | 10.7 × 18.0 px |
>
> **`hawk_dove_mild` is the one the earlier sweep missed**, and its overlap is
> *geometrically identical* to `hawk_dove`'s — the same figure shape with milder
> numbers. Two figures colliding the same way, one counted and one not, is the
> signature of a sweep that walked a list of figures instead of asking the
> corpus a question. The count that mattered for the fix is unaffected (1.45
> clears all six), but the **"four sheets" in the heading above was always
> wrong**: the five originally-named figures live on 2.1, 2.2 and 5.1 — three
> sheets. Corrected in the heading; left visible here so a later reader sees the
> correction rather than a silently different number.

⚠ **AND THE SMALLER VALUES DO NOT CLEAR IT** (same harness, same run):

| candidate | clears | note |
|---|---|---|
| `payoff_fontsize` 13 → 11 | **1 of 5** | and shrinks text in all 29 |
| `cell_size_in` 1.15 → 1.30 | 1 of 5 | `penalty_kick` by 0.3 px — not a margin |
| `cell_size_in` 1.15 → 1.35 | 4 of 5 | `ultimatum_payoff` still hits `'offer 5'` against the rotated `'Proposer'` |
| **`cell_size_in` 1.15 → 1.45** | **5 of 5** | 0 overflow, and all 29 still RECONSTRUCT exactly |

**Acceptance was BOTH measures, because either alone clears a real defect:** the
matrix must have **zero text collisions** AND **reconstruct exactly from the
drawn text artists**. Result with 1.45: **29/29 figures, 0 collisions, 0
overflow, 29/29 reconstruct.** The collision counter is not stuck at zero — the
same function reports 5 on the baseline in the same run.

**There was no per-figure alternative.** `_render_payoff_matrix` forwards no size
and no font size at either tag, and v0.12.0's `payoff_matrix` allowlist is eight
keys, none of them a size. A YAML-side workaround exists — string payoffs
(`".58"`) pass through `_format_pair` verbatim and clear the overlap — and was
**rejected**: it abuses the type, so a later `highlight: nash` would run `max()`
over strings and be silently wrong, and it breaks the redesign repo's
`derive_l2_2_new_keys.py`.

### Blast radius, stated

Text stays at 13 pt, so nothing becomes harder to read; **every payoff matrix
grows** — a 2×2 canvas goes 325 → ~385 px. All 29 change size. That is the cost,
and it is why this is its own release rather than a ride-along.

### Testing

`pytest tests/` — **145 passed, 1 failed, identical with and without this
change.** The failure,
`test_sponsored_search.py::test_R1_declash_does_fire_on_the_two_line_chapter_15_header`,
is **pre-existing and order-dependent**: it fails in the full suite at HEAD too
and passes when that file runs alone. Test pollution in the suite, unrelated to
this change, and not bumped.

---

## [0.13.0] — 2026-09-07 — the undirected forwarding fix, and the boundary test that makes it the last one

⚠ **TAGGED AND IMAGED 2026-09-07, IN `v0.13.0`, ALONGSIDE THE PAYOFF FIX — BUT STILL REACHING NO
STUDENT.** This section previously read *"NOT TAGGED, NOT IMAGED, NOT DEPLOYED … this rides Lesson
10's next touch; it is not worth an engine cycle of its own for one figure."* **The premise
expired**: an engine cycle was cut for the payoff fix, so shipping this one costs nothing extra,
and leaving it parked would have meant carrying a second untagged delta past a release that could
have absorbed it.

**What did NOT change is who can see it.** 10.1 and 10.2 remain pinned to `v0.12.0` — this cycle
repointed **only 2.1, 2.2 and 5.1**, the sheets carrying colliding payoff matrices — so
`bipartite_pairs` still renders its four white circles for every student until L10 is repointed.
⇒ **The standing consequence below is NOT discharged; it changed category.** The authoring tree and
the deployed image still disagree about that one figure, but the fix is now baked in a tag and the
remaining step is a **pin move**, not an engine cycle. L10's next touch repoints and the figure
corrects itself.

**THE FIX (~6 lines).** `_resolve_graph_annotations` — the **undirected** branch — now forwards
`node_groups`, `group_colors`, `group_legend` and `edge_styles`. All four were allowlisted by
`_GRAPH_KEYS_COMMON` / `_GRAPH_KEYS_UNDIRECTED`, so `_check_figure_keys` accepted them, and the
resolver returned none of them: `draw_graph` took its defaults and **the request silently did not
happen.** Only the *directed* resolver had ever forwarded the group keys. `node_groups` accepts the
same `{compute: bowtie|scc}` block the directed branch does, so the two cannot drift into different
YAML dialects; `edge_styles` takes `[[u, v, style], …]` triples, the shape `edge_values` already
uses.

**THE BLAST RADIUS, MEASURED** (2026-08-23; 29 worksheets, 83 graph specs, 70 undirected): **one
figure.** Deployed **10.1 `bipartite_pairs`**, used by `q_28`, whose entire subject is a drawn
division and which rendered as **four identical white circles with no legend**. L11–L14: not
affected. And the concept modules were never affected at all — they call `draw_graph(**kwargs)`
directly, so **10.1's own concept cells coloured their partitions correctly while its question
figure did not.**

**BYTE-IDENTITY HAS ONE KNOWN, INTENDED EXCEPTION — stated rather than left to a failing check.**
Rendering every undirected figure in the corpus through the old resolver and the new one:
**69 of 70 byte-identical; `bipartite_pairs` changes, and that change IS the fix.**
`_draw_grouped_nodes` with an empty `node_groups` is exactly the legacy open-circle pass and
`group_legend` is inert without groups, which is why the other 69 cannot move.

**⭐ THE DURABLE HALF — `tests/test_undirected_forwarding.py` gains a BOUNDARY test.** This bug has
now landed three times on one seam (0.8.0 directed, 0.11.1 `node_size`/`show_labels`, and this),
and each fix forwarded the key someone happened to notice. `_check_figure_keys` enforces *"an
unknown key is an error, not a shrug"* and has a hole exactly where a key is **known to the
allowlist and unknown to the resolver**: `totally_bogus_key` raises, `node_groups` was silent. The
test asserts the invariant instead of the keys —

    allowlist − dispatch-consumed − resolver-forwarded  ==  ∅   (per renderer)

— so a future allowlist entry nobody wires up fires the day it lands. It ships with its own red
case, and MEASURED: it fails on the pre-fix resolver naming all four keys. ⚠ If it ever fails, do
not widen the exemption sets to make it pass; that is how the invariant becomes decoration.

⚠ **Pre-existing and NOT touched here:** `tests/test_sponsored_search.py::test_R1_declash_does_
fire_on_the_two_line_chapter_15_header` fails in a full-suite run and passes when its file is run
alone — a test-ordering / shared-state defect. **Measured at HEAD without this change: same single
failure** (140 passed / 1 failed there, 145 / 1 here, the five extra being the new tests). Not
discharged, and this is not an all-green suite.

**⚠ STILL UNRELEASED AS OF 2026-08-30, AND L11 DEPLOYED PAST IT — THE ARGUMENT THAT MADE THAT SAFE
IS WORTH KEEPING, BECAUSE THE OLD ONE NO LONGER WORKS.** Until this entry existed, a content cycle
was certified by `git diff <tag>..HEAD -- cs470_engine/` being **empty**. It is not empty and will
not be again until this rides L10's next touch, so **that test is retired.** What replaced it at
L11's deploy is a **REACHABILITY** argument, and it is the method to reuse:

1. **Read the diff against `[UNRELEASED]`** and confirm every file in it is intended to be
   unreleased — here `problems.py` (+62), `test_undirected_forwarding.py` (+139), this file (+67),
   `+268/−0`, nothing else.
2. **Ask what the unreleased code can REACH**, not whether it exists. This fix lives entirely in
   `_resolve_graph_annotations`' **undirected** branch. **L11 declares ZERO graph figures** — its
   only kinds are `xy_curve` (4 shared) and `payoff_matrix` (1), and neither concept module calls
   `draw_graph`. So the fix cannot reach the lesson, whatever the diff says.
3. **Confirm from the IMAGE side too**, so the argument has two independent ends: `v0.12.0` lacks
   `_node_groups_from_spec` and `_edge_styles_from_spec` and carries `draw_edge_value_labels`.

⇒ **A non-empty engine diff does not make a cycle an ENGINE cycle. Unreachable code is not shipped
code.** L11 went out as a **CONTENT cycle** on `v0.12.0` — no tag, no build, no image-sync.

⚠ **THE STANDING CONSEQUENCE, restated because it survives this deploy:** the authoring tree and the
deployed image now **disagree** about 10.1 `bipartite_pairs`. A local render of that figure is not
evidence about what a student sees until this is tagged and baked.

---

## [0.12.0] — 2026-08-10 — the edge-value label layer, tagged and imaged for the Lesson 10 deploy

**🎉 DEPLOYED LIVE 2026-08-10 — Gate 5 PASSED** (Hari, live PL): 10.1 and 10.2 both render, grading
records scores, answer keys **30/30 each**, widgets exercised across their range, figures clean —
including the **accepted `5/2` slash collision** in 10.1 `concept_why_communities` at `bridges=4`,
which he confirmed reads at PL scale. **L1–L10 are now ALL live.** Image census: 11 × `v0.7.0` ·
4 × `v0.10.3` · 4 × `v0.11.1` · **2 × `v0.12.0`** = 21.

Cut to serve the **L10 (10.1 + 10.2) deploy**, which cannot run on `v0.11.1`: that image has no
`draw_edge_value_labels`, so every L10 figure carrying betweenness would RAISE on the unknown spec
key. Image `harisundaram/cs470-workspace:v0.12.0`.

**⚠ THE UPRIGHT PATH'S FONT-REGIME RISK WAS REAL, WAS MEASURED, AND DID NOT BITE.** The section
below argued that an upright label gives up the rotated path's width-independence and so must be
re-verified in the container rather than reasoned about. **MEASURED in-container at the deploy,
146 edge labels across every control state of both sheets: own-shaft clearance is EXACTLY
4.500 pt in BOTH regimes, while 100 of the 146 label boxes CHANGE WIDTH** Helvetica → DejaVu (up
to **+1.62 pt** on two-digit labels). **The derived push absorbs the whole font delta, so
`MAX_LABEL_RATIO`'s failure class — a constant measured in one regime and applied in another — did
NOT re-land.** ⚠ **This is evidence FOR the design, not a licence to skip the check**: the
container render is what turned "it should transfer" into "it transfers", and the argument for
re-running it on the next upright consumer is unchanged.

**⚠ MEASURE THE DELTA AGAINST THE TAG, NOT AGAINST THE PARENT COMMIT — the two disagree and only
one of them describes the live corpus.** Read commit-to-commit, the fix pass below is `+184/−33`
and the section header for it says the structural *"no existing line changed"* argument is
unavailable. **That is true of the COMMIT and false of the RELEASE.** MEASURED at this cut:

```
git diff --numstat v0.11.1..HEAD -- cs470_engine/
340   0   cs470_engine/plot_style.py
 49   0   cs470_engine/problems.py
```

**`+389/−0` — zero deletions.** The 33 re-indented lines were themselves introduced by `5ac44e1`,
which was **never tagged and never imaged**, so relative to the engine that is actually deployed
they are not *existing* lines at all — they are new lines edited before their first release. A
zero-deletion tree diff is the strong form: **no line present in `v0.11.1` was removed or
modified**, in order, in either file.

**⚠ AND THIS CHANGES NOTHING ABOUT WHAT COUNTS AS EVIDENCE.** The structural argument is an
argument; the byte-identity run is the evidence, and §2.10's rule stands on its own — *a
byte-identity gate cannot see a render bug in a figure the corpus does not yet contain*, and every
L10 edge-labeled figure is exactly such a figure. Re-proven at this cut against the **tagged**
engine: **1340 render-ids across all 19 deployed worksheets, zero diff**, baseline rendered from a
pristine `git worktree` at `v0.11.1` with `cs470_engine.plot_style.__file__` asserted on both sides
and the pristine copy asserted to **lack** `draw_edge_value_labels`. **The cross-check that the
`__file__` assertion is silent on** (§2.9(b), the concurrency race) is closed here by construction:
the baseline worktree is a detached checkout of the tag, captured after the source stopped moving.

**⇒ The release is additive on the corpus we HAVE.** Repointing a live question to `v0.12.0` needs
no figure re-verification on that evidence. It says nothing about L10's own new figures, which is
what the container gate is for.

### Added — `upright` / `stacked_fractions` on the edge-value layer (2026-08-10)

From Hari's L10 walk: the rotated labels read bottom-to-top on near-vertical edges, and inline
`3/2` is hard to scan against integers on the same figure. Both new flags default **False**, so
the rendering above is unchanged unless a caller opts in — **1340 render-ids across all 19
deployed worksheets re-rendered byte-identical**, baseline from a pristine `git worktree` with
`plot_style.__file__` asserted on both sides and the pristine copy asserted to LACK both symbols.

⚠ **THIS DIFF IS NOT `+N/−0`, AND THE DISTINCTION MATTERS HERE.** The parent `edge_values` layer
above could claim *"+238/−0: no existing line changed"*, which is a structural argument that
nothing could have moved. This one is **`+184/−33`** on the package: the per-edge loop body was
re-indented into an `else:` branch so the rotated path and the upright path sit side by side.
**33 existing lines were touched, so the structural argument is NOT available and the byte-identity
run is the ONLY evidence** — which is why it was captured from a pristine worktree rather than
reasoned about. Do not re-quote this change as "additive" in the `−0` sense; it is additive in
BEHAVIOUR, proven, not additive in TEXT.

- **`upright=True`** draws the label horizontally and pushes it out along the display-space
  perpendicular until its **measured bounding box** clears the shaft by `gap`.
  ⚠ **The push is DERIVED, not a constant, and that is the whole correctness argument.** The
  rotated path's gap is width-independent because the text lies along the shaft — which is what
  carries it across Helvetica → DejaVu (above). An upright label gives that up: an axis-aligned box
  loses `(w/2)|n_x| + (h/2)|n_y|` of clearance to its own corners, and `w` moves with the font. So
  the offset is computed from the label's own extent **at render time, in whatever font is
  resolved**. A points constant measured on the laptop and applied in the container is exactly the
  live `MAX_LABEL_RATIO` bug; this must not re-land it.
  The returned `clearance_points` is measured against the **whole box** on this path (against the
  anchor point on the rotated one), because that is the shape the ink actually occupies.
- **`stacked_fractions=True`** renders a non-unit denominator as `$\frac{p}{q}$`; integers stay
  plain. ⚠ **It uses a NEW `_stacked_value_label`, deliberately NOT `_exchange_value_label`** —
  that formatter is shared with the deployed Lesson-4/5/6 exchange rows and its contract is *never
  mathtext* (the Lesson-4 double-wrap crash class). Widening it would have moved live figures and
  re-landed that class. A test asserts the shared formatter still returns `"3/2"`.
- Forwarded from the YAML as `edge_values_upright` / `edge_values_stacked_fractions`, **allowlisted
  *and* returned** — the same half-change trap as the parent layer.
- **Red cases in the same commit** (`tests/test_edge_values.py::test_upright`, suite now **24/24**):
  a **wider label is pushed further out** (10.61 → 35.34 pt — proves the offset is measured, not
  constant); the push does **not** scale with dpi; omitting the flags is byte-identical to passing
  them False; upright genuinely changes the render; clearance can still go negative.
  ⚠ The dpi check asserts **ratio ≈ 1 within 1%**, not equality: this push is part-measured and a
  text extent comes back through the renderer's own layout rounding (14.8001 vs 14.6881 pt), while
  a frozen `dpi/72` would give ratio **2.0**. Asserting equality would be a gate tuned until green.

### Added — `draw_graph(..., edge_values=...)` and `draw_edge_value_labels`

Betweenness and per-root flow are properties **of an edge**, and every existing annotation layer
writes at a NODE or at a curved arc's apex — a Girvan–Newman figure had nowhere to put its numbers.

- **UNDIRECTED-ONLY, and a directed spec naming it RAISES** from the key check — same precedent and
  reason as `frame_nodes`. `draw_directed_graph` has no such layer and its arcs curve for reciprocal
  pairs, so a straight-chord midpoint would miss the drawn line. **Capability absent LOUDLY.**
- **Allowlisted *and* returned** from `_resolve_graph_annotations`. An allowlist entry alone is half
  a change — that gap is how `node_size`/`show_labels` evaporated on this branch before `v0.11.1`.
- **Three geometry decisions, each measured, none inherited:**
  - the perpendicular is taken in **DISPLAY** space, not data space. The nearest precedent (9.2's
    `render_copying_step`) takes the *data*-space perpendicular — correct there **only** because
    `draw_directed_graph` forces aspect 1.0. `draw_graph` leaves `aspect='auto'`.
  - the offset is in **POINTS** via `offset points`, so matplotlib applies the live dpi and nothing
    freezes `dpi/72` (F7). Asserted at **ratio 2.0000** across dpi 100 → 200.
  - the label is **rotated onto the shaft**, so the gap is its clearance at every point of the text
    and is **independent of glyph width** — which is what carries it across Helvetica → DejaVu.
- **The side is measured, not chosen:** both candidate anchors scored in points against every node
  circle and foreign edge; ties break to `+y`, so the figure never depends on dict order.

### Verified

- **BYTE-IDENTICAL on the deployed corpus: 1340 render-ids across all 19 deployed worksheets, zero
  diff.** Baseline rendered against a **pristine `git worktree` at `a725151`**, `__editable__`
  finder stripped from `sys.meta_path`, old checkout at `sys.path[0]`, **`plot_style.__file__`
  asserted on both sides**, and the pristine copy asserted to **lack** `draw_edge_value_labels`.
  `PYTHONHASHSEED=random`. Package diff `+238/−0` — no existing line changed.
- **Red-case test in the same commit**: `tests/test_edge_values.py`, 13 assertions, all pass —
  including a red case proving the *data*-space recipe would **not** have produced the same offset
  (cos 0.468), so the display-space claim is measured rather than assumed.
- Full suite green: 9 test files unchanged and passing beside the new one.

⚠ **NEVER RENDERED IN THE CONTAINER.** Both regime axes are addressed by *construction* (points
offset; rotation making the gap width-independent) and the dpi axis is asserted locally — but
construction is not evidence. Render it in the built image before the layer's first deploy.

---

## [0.11.1] — 2026-07-17 — Lesson 9 power laws: log axes, the heavy-tail compute layer, and a semantic container gate

The engine pass that serves **both L8's deploy and L9's authoring**, cut as one release. L9 needs
the chapter's visual signature — the **log-log power law** — plus the biased-estimator lesson and a
gate that finally renders in the container. Built against the read-only diagnostic
(`L9_ENGINE_PASS_2_DIAGNOSTIC.md`); where the spec and the code disagreed, the code won (three
corrections recorded below).

**DEPLOYED LIVE 2026-07-17.** Tagged `v0.11.1`, image `harisundaram/cs470-workspace:v0.11.1` pushed to Docker Hub and
synced into PL, and **L8 (8.1 + 8.2) shipped on this release with Gate 5 PASSED** (figures render — including 8.2's
−3.1px leaf; grading records scores; answer-keys 32/32; widgets work). The `frame_nodes` node-6 fix is confirmed clear
end-to-end in the pinned + Reset PL workspace. Consumed by `pl-cs498hs` `28963c8`; L8 concept-cell opt-in in redesign
`025db37`. L9 authoring (the other half this release serves) is not yet started.

### Added — `random_graphs.py` — the Lesson-9 heavy-tail layer (C1 + C3)

- **C1 closed forms** (exact, each naming its E&K authority): `power_law_series(alpha, k_min, k_max)`
  (normalized `P(k) ∝ k^{-α}`; a log-log fit reads slope −α exactly), `power_law_ccdf` (`k^{-(α−1)}`,
  §18.7 Eq 18.4), `exponent_from_p(p) = 1 + 1/(1−p)` (§18.7; docstring warns of the **p=½ collapse** —
  `1+1/(1−p)` and `1+1/p` are both 3.0 there).
- **C3 — the biased α-estimator, TWO distinct mechanisms** (do NOT conflate — a diagnostic
  correction): `alpha_mle` (Clauset 2009 discrete Hill) and `alpha_naive_lsq` (deliberately
  uncorrected — the equal-weighted, empty-bin-dropping LSQ *is* the bug; the docstring is load-bearing).
  - **Figure A — CURVATURE / body bias, present at INFINITE data.** `ek_stationary_indegree(p, k_max)`
    is the EXACT E&K §18.3 rate-equation recurrence (no sampler). `alpha_mle` on it @ k_min=5 reads
    **2.57** (truth 3.0), @50 → 3.0, and is **invariant to the tail cap** — so it is a distribution
    property, not sampling noise. *(The spec called 2.57 "finite-sample estimation bias." Measurement
    refutes that: sample and exact MLE@5 agree to 0.01. It is curvature.)*
  - **Figure B — FINITE-SAMPLE bias.** `ek_copy_indegree_counts(n, p, seed)` is a deterministic
    PCG64-seeded E&K copy-model sampler (the `sample_gnp` discipline; byte-reproducible local↔container).
    Its **frozen, committed** count-table (`data/ek_copy_indegree_p50_seed7_n400000.json`, loaded via
    `frozen_c3_indegree_counts`) makes the naive LSQ **diverge 1.93 → 0.88** as k_min 5→50 — which the
    exact form does NOT show. No live sampler at render time (L9 decision Q2); identity pinned by
    `C3_FROZEN_SAMPLE`'s sha256 and a regeneration test.

### Fixed — `random_graphs.poisson_pmf` — the `k ≥ 171` OverflowError (REQUIRED for F2)

`exp(-lam)·lam**k / factorial(k)` raised at **exactly k=171** (`factorial(171)` > float max), so
`poisson_series(3.0, 1000)` — L9's Poisson-vs-power-law tail — could not be drawn. Now computed in
**log space** (`exp(k·ln λ − λ − lgamma(k+1))`): underflows smoothly toward 0 (1.68e-281 at k=200)
instead of raising, and reproduces every correct k≤170 value to < 2e-13 relative (asserted — the fix
moves no correct value).

### Added — `plot_style.draw_xy_curve` — R1: log axes + the slope primitive

- `xscale` / `yscale` params (`"linear"` default → **byte-additive**; `"log"`; anything else RAISES —
  0.8.0 fail-loudly). Log axes get decade majors + a light minor grid; `_FIGURE_KEYS["xy_curve"]`
  gains the two keys (`distribution` deliberately does NOT — see below).
- **§2.3 ORDERING CONSTRAINT** (measured): the scale is set **immediately after `apply_ax_style`,
  before** the plot and the vline-label block, so the vline label's live `get_ylim()[1]` read lands at
  the **log** top, not frozen at the linear top (F7). Verified.
- `slope_annotation(ax, slope, *, x0, x1, …)` — a rise/run triangle whose vertices are computed in
  **log space**, so the drawn hypotenuse's measured slope IS `slope` to floating precision (0.0e0 error
  at α=2.1 and 3.0). Requires log-log axes (raises otherwise). Wired as an `xy_curve` key.

### Added — `plot_style.frame_nodes_anisotropic` + `draw_graph(frame_nodes=…)` — the node-6 fix (OPT-IN)

Per-axis pad so every node circle clears the frame, keeping `aspect='auto'` (NOT a `frame_signed_axes`
unification). node-6's real cause (F4(e) re-derived) is **aspect ANISOTROPY** — matplotlib budgets the
isotropic x-radius, but the marker's data half-HEIGHT is larger, leaving ~6px vertical clearance that
tips into a clip under compression / container metrics. The pad lifts node-6 to **~34px** and converts
the compressed-figsize clips (−4px) to +12px.

> **⚠ OPT-IN, default off — and this is a STOP-decision for Hari, not a settled default.** Measurement
> refuted the diagnostic's blast-radius prediction: an unconditional robust-clearance fix does NOT move
> "only near-clipping L8 figures." **Deployed L1 `ties_triads` (nodes at ~1px) and L5 (~7px) are
> tighter than L8's node-6 (6px)**, so any general fix reaching node-6 reaches them too. Default-off
> keeps the deployed corpus byte-identical; L8/L9 opt in via `frame_nodes: true`. Whether to keep it
> opt-in or make it default-on (which re-renders + re-verifies deployed L1/L5) is Hari's call.

### Fixed — `draw_distribution` RAISES on a log axis (X1); undirected `node_size`/`show_labels` (X2)

- **X1**: `draw_distribution` now raises on a log axis rather than silently mis-drawing. Its bars/stems
  have **three** y=0 anchors (`set_ylim`, `ax.bar` baseline, `ax.vlines`), so a log axis is a
  silent-wrong-artifact trap; nothing in L9 needs it (every log figure routes through `xy_curve`).
- **X2** (F9/F8 — the 0.8.0 directed fix, re-landed in its undirected sibling): `node_size` /
  `show_labels` were allowlisted but **dropped** by the undirected resolver, so they silently
  evaporated (cost er20_p006 a figure). Now forwarded; a test asserts **both** graph paths honor both,
  so it cannot re-land a third time.

### Fixed — `concept.py` two-column layout — `align_items="flex-start"`

Both two-column HBoxes now top-align their columns instead of stretching the shorter to the taller
(the figure-above-dead-space gap). Layout-only — perturbs no figure's byte-identity.

### Added — `tests/container_gate/` — the SEMANTIC container-render gate (G1)

Runs the L8/L9 log figure invariants through a real kernel (`nbconvert --execute`), NOT a pixel diff.
**Precondition the spec omitted, load-bearing**: the first cell calls `apply_default_style()` — retina
fires only then and only under a real kernel; without it the gate tests the `{'png'}` construct==draw
regime where an F7 freeze is invisible (F2). Tier A (value-level: scale survived, drawn==computed,
slope==−α, no k≥171 overflow, F4 transpose, `draw_distribution` raises on log) + Tier B (extends B7 —
in-view-tick dpi-ratio invariance). Both red cases fire. Validated locally; the in-container run is
gated on the v0.11.1 image.

> **Two diagnostic corrections recorded (code wins):** (1) `ax.get_ylim()[0] > 0` is a **tautology** on
> a matplotlib log axis (a 0 floor is silently clamped to positive), so it is not a red-case-able
> anti-clamp gate — the honest guard is `draw_distribution` raising on log. (2) Tier B's dpi-ratio uses
> a **relative** tolerance (20%): small mathtext carries ~7% hinting noise where an F7 freeze is ~69%;
> B7's absolute 0.5pt (tuned for a 100pt ellipse) false-positives on ~17pt tick labels.

### Regression

Deployed **L1–L7 byte-identical — 969/969 figures** (render_regression, `plot_style.__file__` asserted,
unpinned; 1221 total = 969 deployed L1–L7 + 252 undeployed L8, verified across four independent renders).
node-6 (opt-in, off), R1 (linear default), X1 (guard is a no-op for non-log), and X2 (no deployed
undirected problem figure sets the keys) are all additive; only L8's poisson concept figure may shift sub-pixel
from the log-space `poisson_pmf` re-derivation. `ENGINE_SYMBOLS` +10; drift guard green.

---

## [0.11.0] — 2026-07-14 — probabilistic figures: distributions, sweeps, and a seeded ER sampler

The engine has been **exact-rational-deterministic its whole life** — every figure a fixed
structure rendered the same way twice. Lesson 8 (Erdős–Rényi random graphs) needs three things
it had never done: plot a **distribution**, plot an **arbitrary x-y sweep**, and **sample a
random graph**. This is the renderer-first pass that unblocks WS8's concept cells; no worksheet
was authored. **There is no textbook chapter for L8** (E&K has no random-graph chapter), so for
every number here **the derivation is the ground truth** and each helper names its theorem.

### Added — `cs470_engine/random_graphs.py` — ER theory, computed EXACTLY (never sampled)

Pure-`math` closed forms, each with its authority in the docstring:

- `binomial_pmf(k, n, p)` = `C(n,k) p^k (1-p)^(n-k)`; `poisson_pmf(k, lam)` = `e^-lam lam^k/k!`.
  **Exact** (`math.comb` / `math.factorial`), never a sample estimate.
- `degree_distribution(n, p)` = `Binomial(n-1, p)` (**M4** — a node has `n-1` i.i.d. potential
  neighbors). `binomial_series` / `poisson_series` are the plotting-ready `(k, prob)` lists.
- `expected_degree(n, p)` = **`np`** (**M5**), `expected_edge_count` = `C(n,2)p` (**M3**).
- `giant_component_threshold(n)` = `1/n` (**M9**, Erdős–Rényi 1960; `np = 1`),
  `connectivity_threshold(n)` = `ln(n)/n` (**M10**, Erdős–Rényi 1959; `np = ln n`, natural log).
- `giant_component_fraction(c)` — the flagship curve's ordinate: the giant fraction `S` solving
  the self-consistent `S = 1 - e^{-cS}` (Poisson-branching-process survival; **M9**), by
  bisection. `S = 0` for `c ≤ 1`, positive for `c > 1` — the knee is exactly at `np = 1`.
- `largest_component_fraction(G)` — a **MEASURED** quantity off an actual graph, named
  *distinctly* from the theoretical `giant_component_fraction` so a sample can never masquerade
  as a theorem.

**Convention (Hari's fixed decision):** thresholds are stated on the `np` basis. ER theory
lives in the `n→∞` limit, where `np` and the exact finite-n mean `(n-1)p` coincide; the
`1/n` vs `1/(n-1)` gap is an `O(p)` finite-n artifact, **not** a real distinction in this
regime. `expected_degree` returns `np`; its docstring reconciles that with the exact
`(n-1)p` mean of the degree distribution it also computes, so the two are never silently
inconsistent (the degree-dist mean IS `(n-1)p` — asserted in the tests).

### Added — `plot_style.draw_distribution` (R1) and `draw_xy_curve` (R2)

The engine's **first histogram/bar and first arbitrary line chart** — every prior `ax.plot`
was welded to an auction formula. Both are **domain-agnostic**: they take already-computed
`(x, y)` data and only DRAW it (bars for the reference pmf, stem+markers for an overlaid limit
law; lines + labeled threshold verticals for a sweep). Keeping compute out of the renderer is
what lets a test assert *the bars ARE the pmf*. Round-trip through `apply_ax_style` like every
other axes. New `DISTRIBUTION_STYLE` dict; palette pulled from `COLORS`.

### Added — dispatch kinds `distribution` and `xy_curve` (`problems.py`)

`compute:` asks for the CONCEPT and the dispatch runs the exact helper (same anti-drift rule as
the L6 `node_values`): `{dist: degree|binomial|poisson, …}` for a pmf overlay; `{curve:
giant_fraction, n, p_min, p_max, points}` + `thresholds: [giant, connectivity]` for the
phase-transition curve (verticals derived from the threshold helpers, not typed). Explicit
`series:` / `curves:` accepted for the literal case. Both kinds are **fail-loudly** — an unknown
key raises (`_check_figure_keys`), and the unknown-*kind* message lists them.

### Added — `random_graphs.sample_gnp(n, p, seed)` — the seeded ER sampler (optional concept only)

`G(n, p)`: each of the `C(n,2)` pairs present independently w.p. `p` (**M1** — G(n,p), *not*
G(n,m)). The code is the model literally: it draws **one uniform per `C(n,2)` pair** in fixed
upper-triangle order (`np.triu_indices`, `== itertools.combinations(range(n), 2)`) and includes
`(u,v)` iff its draw is `< p`.

**RNG — the whole ballgame for a sampled figure.** A numpy `Generator` over an **explicit
`PCG64` bit generator** seeded from the integer `seed`. numpy's stream-compatibility policy
guarantees a given BitGenerator + SeedSequence yields the **same stream across numpy versions**,
so the same seed gives the **same edge list byte-for-byte** on the laptop and in the container.
It does **not** delegate to `networkx.gnp_random_graph` — that is G(n,p) too (confirmed:
`nx.erdos_renyi_graph IS nx.gnp_random_graph`), but it seeds off Python's `random` via
`@py_random_state` and its internals can shift across networkx versions; owning the draw makes
reproducibility depend only on the pinned numpy bit generator. `seed` is a **required int** — no
seeding off time/hash/PID (that would break byte-identity). This is the same class of bug as
0.10.1's frozen-dpi ellipse: correct locally, potentially wrong in the container — so it was
**proven in the container, not assumed** (below).

### New dependency — `numpy` (for the sampler only; R1/R2 need none)

**R1/R2 — the distributions and sweep curves — are EXACT computations, not sampled estimates:**
`binomial_pmf`/`poisson_pmf`/`giant_component_fraction` are closed forms in pure `math`. **numpy
is imported lazily *inside* `sample_gnp` only** — the sole capability that draws — so a worksheet
plotting only distributions and curves pulls in no RNG dependency at all.

Declared in `pyproject`. **Adds no package to the deployed image** — the base
`prairielearn/workspace-jupyterlab-python` conda env already carries numpy (2.4.4). Confirmed
in a locally-built v0.11.0 image: engine imports, **numpy imports under `python -s`** (the
kernel's path, no user site — invariant #4), and **exactly one kernel** stays registered
(GATE 1 — numpy is a library, not a kernel).

### Container-reproducibility proof (the dpi lesson: a local render is not evidence)

Built the working-tree engine into `cs470-workspace:v0.11.0-test` (same base + root-install
discipline as the production Dockerfile). Then:

- **Sampler byte-identity, real `sample_gnp`, 4 cases** `(50,.06,470)`, `(20,.20,7)`,
  `(100,.03,2026)`, `(8,.5,1)`: the sorted-edge-list sha256 is **identical local (numpy 2.4.3)
  vs container (numpy 2.4.4)** for all four. (The PNG cannot be byte-identical across
  environments — Helvetica local, DejaVu in the image — so the proof is at the RNG/edge-list
  level, which is exactly the stability question.)
- **Eyeballed all three capabilities IN THE CONTAINER** (DejaVu, rendered at retina 200 dpi):
  the degree histogram, the binomial→Poisson overlay (bars **visibly converge** onto the Poisson
  stems as `n` grows at fixed `λ=3`: badly off at `n=6`, hugging at `n=50`), and the
  phase-transition curve (**knee exactly at `p=1/n=0.02`**, connectivity vertical at `ln50/50`,
  range straddling both). The plotters use no construction-time-frozen dpi quantity (all
  points/data based), so layout is dpi-invariant by construction.
- The new test suite **passes in the container** too (12/12).

### Testing — value-level gates for the non-node-link figures + red cases

`tests/test_random_graphs.py` (12 tests, plain asserts):

- **COMPUTE**: pmfs normalize to 1; known exact values (q12 `P(deg=2)=0.302`; q16 `e^-2=0.135`
  ≠ 0; T5 `Poisson(2)=0.271`); degree-dist mean `=(n-1)p`; thresholds `0.02` / `0.0782`; giant
  fraction satisfies the fixed point and knees at `c=1`.
- **THE FIGURE SHOWS WHAT THE MATH SAYS** — `edge_audit`/`label_audit` are node-link auditors
  and **cannot see** a bar chart or a line plot; the byte-identity harness only proves a figure
  did not *move*. So the right gate is **value-level**: render through the real dispatch, pull
  the drawn bar heights / marker ordinates / curve `y` back off the Matplotlib artists, and
  assert they equal the `random_graphs` pmf/curve to 1e-9. Each carries a **RED CASE** (compare
  against a perturbed pmf / a shifted knee — the assert must fail), proving the gate can fail.
- **SAMPLER**: same-seed determinism; it IS G(n,p) not G(n,m) (edge count varies across seeds;
  `p=0`→empty, `p=1`→complete); the seed contract (non-int raises); n/p red cases.

### Render regression (0.10.3 → 0.11.0, 969 figures, `PYTHONHASHSEED=random`, ×2)

**0 of 969 moved.** L1–L7 render **byte-identical** to 0.10.3 (`plot_style.__file__` asserted
against the working tree; baseline and after each captured twice at random hashseed and
self-identical). This pass is purely **additive** — new modules and new dispatch branches, no
existing path touched. `ENGINE_SYMBOLS` in the redesign repo gained the 14 new public helpers;
its drift test is green.

**Not tagged, imaged, or deployed** — engine code + `pyproject` are at 0.11.0; the release
(tag → `--no-cache` image build → deploy) is a separate step.

## [0.10.3] — 2026-07-14 — IN / OUT, placed against the space they actually occupy

### Fixed — the bow-tie's lobe labels were centred against a row they were not sitting in

**This placement has now been wrong TWICE, in opposite directions, and a human found both.**
0.10.2 moved `IN`/`OUT` off the lobe's area centroid and onto the midpoint of the lobe's
**whole x-extent** (`-span/2`). That is the middle of the row at `y = 0` — but the labels were
**lifted to `y = 0.45*half_h`** to clear the flow arrow, and the lobe is a TRIANGLE WITH ITS
APEX AT THE ORIGIN, so it **tapers**: at the label's own height the lobe only reaches
`x = -0.45*span`. The label was therefore centred against a part of the shape it was not in,
came out jammed against the taper, and **its box hung off the edge of its own lobe.**

    placement                        IN's x     box inside the lobe?
    -2*span/3   area centroid         -2.67     yes — legal, just off-centre
    -span/2     whole x-extent (0.10.2) -2.00   NO  — box left the lobe   <- shipped
    -span*0.80  outboard of the arrow  -3.20    yes                       <- 0.10.3

**Now:** each label sits **outboard of its flow arrow, on the arrow's own axis (`y = 0`)** —
centred in the lobe span the arrow leaves free, the midpoint of `[span, flow_tail]`. The
figure reads as one horizontal line, which is the bow-tie's actual claim:
**IN → (arrow) → SCC → (arrow) → OUT.** The lift existed only to dodge the arrow; the label is
now *beside* the arrow, so the lift had no remaining job.

`flow_tail` is now **one constant with two consumers** — the arrow is drawn from it and the
label is placed from it — so the label cannot drift onto the arrow if the arrow ever moves (F8).

### Added — `tests/test_schematic_geometry.py` (B8), with a red case

Asserts each lobe label's box is **fully inside the lobe it names**, **clear of that lobe's
flow arrow**, and **mirror-symmetric** with its opposite. The red case replays both historical
placements: `-span/2` **reds** (its box leaves the lobe).

**And it says what it cannot see:** the *centroid* placement passes every check in the file —
it was legal and merely ugly. **Whether a label is well placed inside a legal region is an
eyeball call, and this gate does not make it.** A green B8 is not permission to skip looking.

### Render regression (0.10.2 → 0.10.3, 860 figures, `PYTHONHASHSEED=random`)

9 moved — **all of them 6.1's bow-tie schematics** (`q_8`, `q_9`, `q_12`, and
`concept_bowtie_explorer` in all six states). **L1–L5: 0 of 851 moved. 6.2: 0 moved.**

## [0.10.2] — 2026-07-14 — the blob was never in points: a frozen dpi, found only in the container

### Fixed — `_points_ellipse` froze its dpi at construction (LESSONS.md F7, instance six)

**The bug shipped, and every local render said it had not.** In the live PL workspace the
bow-tie schematic's `DISCONNECTED` and `TENDRIL` labels overflowed their blobs by ~1.6x.
Locally — dispatcher, `build.py`, `edge_audit`, `label_audit`, a bare `savefig` — they were
enclosed at 0.80 fill. Both measurements were correct. They were measuring different worlds.

`_points_ellipse` sized its ellipse with `Affine2D().scale(fig.dpi / 72)`, which **freezes
the dpi at construction**. Text does not freeze: matplotlib scales a fontsize by the
RENDERER's dpi at DRAW time. So the ellipse was never points-sized at all — it was
**pixels, frozen at construction, wearing a points costume**:

    effective ellipse size = w_pts * (construct_dpi / draw_dpi)

and it only looked right when those two happened to be equal.

**Why the container is different, and why nothing local could ever have caught it.** This
module's own `apply_default_style()` runs

    ipy.run_line_magic("config", "InlineBackend.figure_format = 'retina'")

**guarded by `if get_ipython() is not None`.** In JupyterLab that fires: retina makes
`print_figure` draw at **2x** `fig.dpi`, so the ellipse rendered at half its intended point
size while the label stayed put. In every local context `get_ipython()` is `None`, the magic
silently no-ops, construct dpi == draw dpi == 100, and the frozen scale is *accidentally
right*. **The environment was an unenumerated axis.** Measured, same figure, same engine:

    context     draw dpi   font          DRAWN text   ELLIPSE   ratio
    local          100     Helvetica       72.2pt      90.3pt   0.80  enclosed
    container      200     DejaVu Sans     78.9pt      49.7pt   1.59  OVERFLOW

The fonts differ too (the container has no Helvetica) — but that is a red herring: the blob
is sized from the extent measured in whatever face is live, so the font cancels out of the
ratio exactly. **Only dpi drove it.**

**Fixed at the cause:** the scale is now `fig.dpi_scale_trans`, matplotlib's own inches->pixels
transform, which `Figure._set_dpi` mutates **in place** on every dpi change and therefore
re-evaluates at draw time. Not a fudge factor — a fudge factor fixes 200 and breaks 150.

### Fixed — IN / OUT sat at the lobe's AREA CENTROID, which is not its visual centre

A triangle's centroid is a third of the way from its base, so on two mirrored lobes it pulled
`IN` left and `OUT` right by `span/6` each, in opposite directions — the signature of a
centroid, and visible on the live render as "not centred" in either lobe. A correct rule
computing the wrong quantity: a label is centred against the shape's **extent**, which is what
the eye bisects, not against its **mass**. Now at the midpoint of the lobe's x-extent.

### Added — `tests/test_dpi_invariance.py` (B7), with a red case

Sweeps the dpis a figure actually ships at (100 = inline `png`, 200 = `retina`, plus 150 so a
2x-only fudge fails), asserts `_points_ellipse` is point-invariant and every fringe label is
enclosed, and asserts the text/blob ratio is **font-independent** — so a local pass means
something about the container. The red case rebuilds 0.10.1's frozen transform and proves the
gate reds on it (100pt -> 50pt at 200dpi).

### 🧨 The render-regression gate was structurally blind to this, and is now labelled

`render_regression.py` saves at `dpi=100` — **the construction dpi** — so every frozen-basis
bug cancels inside it. Had 0.10.2 fixed *only* the dpi, that gate would have reported **860/860
byte-identical** and called the change additive. **Byte-identity answers "did the corpus move",
not "is the unit basis sound".** Noted next to the constant; the dpi axis belongs to B7.

### Render regression (v0.10.1 -> 0.10.2, 860 figures, `PYTHONHASHSEED=random`)

**9 moved, all of them 6.1's bow-tie schematics** — `q_8`, `q_9`, `q_12`, and
`concept_bowtie_explorer` in all six states. **L1-L5: 0 of 851 moved. 6.2: 0 moved.** The nine
moved because of the IN/OUT reposition (the dpi fix is a no-op at the harness's dpi, which is
the whole point above). Deployed L1-L5 stay on the v0.7.0 image and are untouched either way.

## [0.10.1] — 2026-07-13 — the schematic's ink-vs-data pass, and a warning that must not ship

Polish on 0.10.0's `bowtie_schematic` / `stack`. **NOT tagged, NOT deployed.**

### Fixed — a UserWarning was rendering ABOVE the student's figure

- **`kind: stack` emitted `UserWarning: This figure includes Axes that are not compatible
  with tight_layout`.** The figure was fine; the warning was not — it draws as a red box
  above the figure, and a course that trains students to ignore warnings has taught them
  the wrong habit.
- **It had nothing to do with the equal-aspect axes.** The cause is
  `gridspec_kw={"hspace": ...}`: that marks the GridSpec as having locally-modified
  subplot params, and matplotlib's `get_subplotspec_list` then returns `None` for those
  Axes, which is exactly the condition the warning reports. Verified both ways — a plain
  two-row `subplots` with equal-aspect children does not warn, and the same call *with*
  `gridspec_kw` warns even with no aspect set. The panel gap is now requested through
  `tight_layout(h_pad=...)`, which leaves the GridSpec alone. **Scoped fix, no
  warning-suppression anywhere.**

### Fixed — the fringe blob was DATA-sized and its label was INK-sized

- **🧨 THE FOURTH INK-VS-DATA BASIS ERROR IN THIS ENGINE**, after `pendant_stub` (pre-0.7.0),
  the collision search's binding dimension (0.8.0) and the reciprocal arc's bow (0.10.0).
  A fringe blob was an `Ellipse` with radii in DATA units holding a label in POINTS. A
  label's width in data units is (its point width) / (points per data unit), which moves
  with the panel — so the two bases never tracked. Measured across the three panels this
  schematic actually ships in, "DISCONNECTED" spanned **2.48 / 2.11 / 1.88 data units**
  against a fixed **1.90**-unit oval: it **overflowed in two contexts and just fitted in the
  third**.
- **The blob is now sized in POINTS, from its own text**, positioned at a data coordinate
  (`_points_ellipse`), with the width solved from the ellipse-contains-a-box condition so
  the label is enclosed **by construction, not by taste**. The text extent is read with
  `_text_extent_pts`, which depends only on font + string + size and is therefore invariant
  under panel size, figure size **and `tight_layout`** — which matters, because a text's box
  in DATA units is **not** invariant under `tight_layout` (measured: 2.506 → 2.086 data
  units, a 17% shrink).
  ⚠️ **That refutes `_data_bbox`'s docstring**, which claims a data-space box survives the
  rescale. It does for an artist defined in data units; it does **not** for text. Flagged,
  not changed — `_declash_annot_column` is gated structurally and does not depend on it.
- **The brief's diagnosis was inverted, and the measurement is why we know.** The font size
  was *already* points-based and identical (11pt / 9pt) in every context; making it "more
  points-based" would have fixed nothing. The offender was the container.

### Fixed — three text defects in `draw_bowtie_schematic`

- **`IN` / `OUT` are centred.** They sat outboard of their flow arrows (mirror-symmetric, but
  reading as off-centre in both lobes). They now sit at the lobe's **centroid** in x
  (a third of the way from the base), lifted clear of the arrow along y=0. One rule, both
  lobes.
- **Labels are drawn in INK-BLACK, not in their role's colour. LEGIBILITY BEATS SEMANTIC
  MUTING.** `DISCONNECTED`'s role colour is the muted-grey token, so it was pale grey text on
  a pale grey blob; `IN` was a washed-out sky blue. The roles are still colour-coded — by the
  region's **fill and outline**, which is what has to match the role-coloured graph. The label
  was encoding something the fill already said.
- A **dimmed** label (when another role is highlighted) now sits at alpha 0.78, not 0.45. The
  focusing is done by the region (whose fill drops to 0.10); the label only steps back.

### Changed — the schematic is the same SIZE in both places it appears

Its labels are ink and are identical at any panel size, but its **lobes are data** and scale
with the panel. So 6.1's concept cell (8.6 × 9.4, ratios 0.90/1.0) and `bowtie_over_web16`
(schematic panel figsize `[8.6, 3.7]`) are tuned to give the schematic a panel of **4.92in and
4.95in** — a 0.6% match. Without that, a student meets the same schematic at two different
sizes.

### FINDINGS

- **The deployed corpus is untouched: 681/681 byte-identical** vs the 0.9.0 baseline, with
  `plot_style.__file__` asserted against the baseline checkout, unpinned, twice per engine,
  self-diffs identical. All 120 moved figures are in 6.1 / 6.2 (undeployed).
- **Engine 0.9.0 cannot render 6.1 any more** — it raises on `kind: bowtie_schematic` and
  `kind: stack`. That is the fail-loudly dispatch working, and it means the baseline
  comparison has to be scoped to the deployed corpus, which is the corpus the gate is for.

---

## [0.10.0] — 2026-07-13 — the reciprocal-edge fix, the bow-tie schematic, stacked figures. **NOT tagged, NOT deployed**

Lesson 6's renderer pass. One shipped bug that made a figure state the opposite of its
caption, and two capabilities the L6 walkthrough proved were missing.

### Fixed — reciprocal edges were drawn as ONE curve, not two

- **🧨 A reciprocal pair's two arcs were SUPERIMPOSED. There was never a second code
  path.** The walkthrough reported 6.2's F⇄G rendering as an unreadable blob in the leak
  concept cell and as a single **double-headed arrow** in q_15, and reasonably inferred
  two renderers. There is one: both figures emit two single-headed `FancyArrowPatch`es
  through `draw_directed_graph` → `_reciprocal_rad`, with **identical** parameters. The
  two appearances are the same defect at two axes scales.

  `arc3` places its control point at `mid + rad * (dy, -dx)` with `d = end - start`.
  **Reversing an edge already flips `d`, and therefore already flips the perpendicular.**
  `_reciprocal_rad` negated `rad` on top of that — which flips it *back*. Both halves got
  the same control point and were drawn as **the same curve**:

      F->G, rad=+0.18  ->  control (2.25, -0.27)
      G->F, rad=-0.18  ->  control (2.25, -0.27)     <- identical

  The docstring's stated intent ("each half bows the opposite way") was right; the code
  did the exact opposite. The sign is now **constant** — each direction bows to the side
  its own travel direction picks, which is just as iteration-order-independent.

  This is not cosmetic. A double-headed arrow reads as **undirected adjacency**, the one
  notion Chapter 14 teaches students to abandon, and it destroys the leak cell's claim:
  the mechanism *is* that F and G point only at each other, and the picture has to show
  two arrows.

- **The bow is now a fixed length in POINTS (`reciprocal_edge_offset`, 10pt).** `arc3`'s
  `rad` is a fraction of the CHORD, so even with correct signs a fixed rad bows a short
  edge by a tiny absolute amount: F⇄G's 1.5-unit chord (~56pt) separated by ~10pt against
  a 16pt node radius. **This is the same data-unit basis bug as `pendant_stub` before
  0.7.0** (29.6× spread → 1.0×). The rad is now solved for per edge from the axes scale,
  so long edges bow gently and short ones bow more — the separation is what stays
  constant, because separation is what legibility depends on.

### Added — two new figure kinds

- **`bowtie_schematic` — a NEW FIGURE CLASS: regions and flows, not nodes and edges.**
  The engine had nothing that could draw it; every renderer here drew a node-link
  diagram, a table, or a curve. Draws the IN lobe, SCC core, OUT lobe, a tendril off IN,
  a mirror tendril off OUT, a tube bypassing the core, and a disconnected fragment — a
  qualitative recreation of Broder / E&K §13.6, **not** a port of the raster.
  `highlight=` brings one role forward so a single authored figure serves several
  questions.

  This partially reverses the blueprint's "colour a real graph by role instead" call.
  That was right not to port and right that the role-coloured graph is good — but the
  schematic is not redundant, because the two teach different things: the schematic
  **orients** (here is the shape of the web, here is where the fringes live); the
  role-coloured graph **mechanizes** (roles are computed from edges; one link moves a
  page between them). Colours come from the existing `BOWTIE_COLORS`, so a role means one
  colour across both figures.

  Regions are `Ellipse`/`Polygon`, never `Circle` — deliberately. `edge_audit` reads a
  circle as a NODE, and would otherwise confidently audit the flows of a figure that has
  no graph in it.

- **`stack` — two or more figures stacked vertically as one figure**, plus
  `plot_style.stacked_axes()` for the concept seam. Needed in two independent places
  (6.1's q_15 wants the schematic above the university network; 6.2's random-walk cell
  wants the 8-page graph above the walk table, which currently asks a student to imagine
  a walker on a network it never shows). **Neither seam could express it**: a section's
  `figure:` is one spec and every renderer called `plt.subplots` itself, while
  `concept.py` hands a render function exactly one axes. `_render_graph` is now split
  into `_draw_graph_into(ax, spec)` + a wrapper — the byte-identical corpus proves the
  split moved nothing.

  **Panel heights are DERIVED, not declared.** Every figure here locks equal aspect, and
  `frame_signed_axes` chooses its limits to fit the axes box it is GIVEN — so the box's
  shape is an *input* to the drawing. Hand-guessed ratios produce two correct drawings
  separated by a third of a page of white space that `tight_layout` cannot reclaim,
  because the space is inside the axes. Each child's own `figsize:` is its statement of
  shape, and the stack sizes itself from those before drawing.

### Fixed — a test that ENCODED the bug

- `test_only_reciprocal_edges_curve` asserted that the two halves of a pair take
  **opposite-signed** rads. That is precisely the defect. The sign of an internal number
  was never the property worth testing; where the two arcs END UP is. Replaced, and the
  geometric property is now pinned against the rendered path in the redesign repo's
  `test_edge_audit.py`.

### FINDINGS

- **The render-regression gate is scoped exactly.** 915 figures, unpinned, twice per
  engine; both engines self-diff identical (so the determinism is real, not a pinned
  seed). **The deployed L1–L5 corpus is byte-identical — 0 of 685 figures moved.** All 34
  diffs are in 6.2, and they are one-to-one with the figures that contain a 2-cycle
  (`pr8_leak`'s F⇄G, `pr3`'s A⇄B, and the two concept cells that draw them). Every 6.2
  figure *without* a reciprocal pair is unchanged; 6.1 and 7.1 are untouched, and 6.1 has
  no 2-cycle anywhere, which is why.
- **⚠️ The gates cannot see any of this, and both bugs found by eyeballing.** The
  coincident-arc bug passed every numeric test for two releases. The bow-tie schematic's
  TUBE was drawn bowing straight THROUGH the SCC core — labelled TUBE, meaning "bypasses
  the core" — on the first cut, with the `arc3` rad sign backwards *again*. No gate can
  see either. **`arc3`'s sign convention has now produced three separate bugs in this
  engine. Compute the control point before trusting it.**

---

## [0.9.0] — 2026-07-12 — sponsored search (Ch.15): the four-column figure, VCG/GSP, and three latent bugs. **NOT tagged, NOT deployed**

The renderer-first gate for Lesson 7. Chapter 15's foundational figure could not be
drawn at all, VCG and GSP did not exist, and three bugs in shipped code were waiting
for the first rectangular market to walk into them.

### Added — renderer

- **The two annotation columns are now GENERAL, and symmetric.** Each entry may be a
  SCALAR, a VECTOR, or a pre-formatted string, and each column's header is a caption
  you pass (`price_label=`, `valuations_label=`). This is what unlocks E&K's Fig 15.2
  / 15.6 — `clickthrough rates | slots | advertisers | revenues per click`, four
  columns and no edges — and all five of the worksheet's `bi-partite*.pdf` figures,
  which are that same shape. Through 0.8.1 the right column ITERATED its argument (a
  scalar raised `TypeError: 'int' object is not iterable`) and both headers were the
  hardcoded literals `"price"` and `"valuations"` — so even a 1-vector workaround
  would have captioned a clickthrough rate as a *price*, on the one figure whose whole
  point is that it is not one. Defaults are the old literals, so every Chapter-10
  caller is untouched.
- **`_declash_annot_column`** — a wide column title and a two-line header OVERPRINT
  each other ("advertisers" is 1.54 data units against the 0.5 the header sits at, and
  a second header line grows up into the title's row). The figure rendered
  `advertisersrevenues`. **No numeric gate can see this** — every number on the figure
  is correct — **and the byte-identity gate cannot see it either**, because the figure
  is new and has no baseline. It was found by LOOKING at the figure, which is the only
  thing that finds this class.

### Added — compute (Chapter 15, derived from the chapter)

- **`sponsored_search_valuations(rates, values)`** — `v_ij = r_i * v_j`, the conversion
  the whole chapter rests on, plus **`pad_sponsored_market`**, the fictitious
  clickthrough-rate-0 slot that squares the market (E&K Exercise 6 makes the padding
  step 1 of the mechanism, not bookkeeping).
- **`vcg_prices(valuations)`** — the **HARM RULE**, Equation (15.1):
  `p_ij = V^S_{B-j} - V^{S-i}_{B-j}`. Returns the prices, the assignment, the revenue,
  and — deliberately — the **two welfare terms behind each price**, so a worksheet can
  SHOW the subtraction instead of asserting the answer.
- **`gsp_outcome`**, **`gsp_deviations`**, **`is_gsp_equilibrium`** — the generalized
  second-price auction: slot *i* to the *i*-th highest bidder at the *(i+1)*-st highest
  bid, cumulative `r_i * b_{i+1}`. `gsp_deviations` names the *specific* profitable lie
  rather than merely reporting that one exists.

> ⚠️ **VCG IS NOT SOURCED FROM THE ASCENDING AUCTION, AND MUST NEVER BE.** §15.9 proves
> the VCG prices ARE the minimum market-clearing prices, so it is tempting to compute
> them by running `ascending_auction_rounds` and reading the prices off. That agreement
> is a **THEOREM ABOUT TWO CONSTRUCTIONS, NOT A DEFINITION OF EITHER**. Sourcing VCG
> that way teaches the wrong derivation even when the number lands right — the student
> never meets the harm rule, which *is* the conceptual content of VCG — and it makes
> the chapter's deepest result unfalsifiable by construction, since the two "different"
> computations would be the same code and would agree no matter what. `vcg_prices`
> differences two welfare optima and never looks at a price;
> `test_vcg_agrees_with_the_ascending_auction` then compares two genuinely independent
> computations, which is the only reason that comparison carries information.

### Fixed — three latent bugs in shipped code, independent of Lesson 7

- **B1. `optimal_assignment` SILENTLY RETURNED `None` when agents > objects** — the
  canonical sponsored-search shape, and E&K Exercise 1 verbatim (3 advertisers, 2
  slots). It brute-forced `permutations(range(m), n)`, which is EMPTY when `n > m`, so
  the running best never left its `None` initializer. Nothing raised. The `None` then
  travelled to `draw_bipartite_market` and died on `None.items()` — an `AttributeError`
  blamed on the renderer, three frames from the fault. It now computes the answer,
  which exists: every object goes to a distinct agent, and the agents who get nothing
  are absent from the returned dict.
- **B2. `ascending_auction_rounds` returned a 69-round trace that never cleared** — on
  the same market. With more buyers than sellers the set of ALL buyers is constricted
  at every price vector, so no prices can EVER clear; the loop ran its defensive
  round-bound to exhaustion and handed back a meaningless final price vector,
  indistinguishable to any caller reading `rounds[-1]["prices"]` from a trace that
  cleared. It now raises, and names the remedy.
- **B3. `_bipartite_vector_label` mangled scalars and strings** — `TypeError` on `3`;
  and `"10"` was walked character-by-character and rendered as **`[1, 0]`**. The second
  is the worse one: it did not raise, it drew a wrong number onto a figure.
- **`note` and `edge_style` were forwarded by the bipartite dispatch but never
  whitelisted**, and `_check_figure_keys` runs first — so `note:` on any bipartite
  figure RAISED, and the renderer's entire note branch was dead code, unreachable from
  YAML since the day it shipped.

### Not changed — and proven so

- **Render regression: 858/858 figures BYTE-IDENTICAL** to 0.8.1 across all 13
  worksheet YAMLs, both seams (dispatch + concept cells). Baseline rendered from a real
  0.8.1 checkout with `cs470_engine.plot_style.__file__` **asserted** to resolve inside
  it before a single figure was drawn — `PYTHONPATH` does not shadow an editable
  install, and a baseline that silently imports the working tree compares 0.9.0 to
  itself. Run **unpinned** (`PYTHONHASHSEED=random`), twice per engine; both self-diffs
  clean.
- **The de-clash is gated on the header containing a NEWLINE**, which is what makes the
  above true *by construction*: every header in the live corpus is a single word, so the
  gate cannot open on them. An earlier version of this change tested the measured boxes
  alone and **moved 71 live figures** — the measurement runs pre-`tight_layout`, where
  text extents in data units are not yet final, and it grazed on Lesson 4's long titles
  ("Sellers (1 real + 2 fake)"). `tight_layout` is **not idempotent**, so the renderer
  cannot simply call it and measure the truth. `test_R1_declash_never_fires_on_a_single_line_header`
  pins this.

### 🧨 FINDINGS — the load-bearing ones. Read these before touching Ch.15 or the bipartite renderer.

**1. VCG comes from the HARM RULE. It must NEVER be sourced from the ascending auction.**
E&K §15.9 *proves* the VCG prices equal the minimum market-clearing prices, so it is
tempting to compute them by running `ascending_auction_rounds` and reading the prices
off. **That coincidence is a THEOREM ABOUT TWO CONSTRUCTIONS, NOT A COMPUTATION OF
EITHER.** Sourcing VCG that way teaches the WRONG DERIVATION even when the number lands
right — the student never meets the harm rule, which *is* the conceptual content of VCG —
and it makes the chapter's deepest result **unfalsifiable by construction**: the two
"different" computations would be the same code, and would agree no matter what.
`vcg_prices` differences two welfare optima (Eq. 15.1) and never consults a price, a bid,
or an auction. The agreement is therefore a **TEST**
(`test_vcg_agrees_with_the_ascending_auction`, six markets — on Fig 15.8 both give
40, 4, 0), and it is available to a concept cell as a result to *show*, not an assumption
that was smuggled in.

**2. GSP does NOT dominate VCG on revenue.** E&K's own example: GSP yields **48** at one
equilibrium and **34** at another, with VCG at **44** *in between*. So `34 < 44` — and the
source worksheet's concluding claim that GSP revenue always beats VCG is **unconditionally
false**. Pinned by `test_the_revenue_race_GSP_DOES_NOT_DOMINATE_VCG`, which asserts
`not (lo >= vcg)` so the claim cannot creep back in.

**3. ⚠️ FALSE PREMISE — "a long header would be silently CLIPPED." IT IS NOT.**
matplotlib `Text` has **`clip_on=False`** by default, and the save path uses
**`bbox_inches="tight"`** — so text overflowing the axes still DRAWS, and the saved PNG
simply grows to include it. This is not theoretical: **0.8.1's `"price"` header already
spills outside the axes on every Lesson-4 figure**, and those figures are fine. A fix
premised on clipping — sizing the frame to fit the caption — **moved 71 live figures and
was reverted.** The real defect was never clipping; it was two texts OVERPRINTING each
other. Recording it because it is an intuitive, wrong premise that will otherwise be
re-adopted by the next person who sees a caption hanging off the axes.

**4. ⚠️ `tight_layout` IS NOT IDEMPOTENT.** Calling it twice on the same unchanged figure
produces a **different PNG each time** (verified: three calls, three hashes). So a renderer
CANNOT call `tight_layout` internally in order to measure true post-layout text extents —
doing so drifts the layout and moves the entire live corpus. This is the reason the
title/header de-clash is gated **structurally** (on a newline in the header, the actual
cause: the header is anchored *below* the title and only a second line can rise into its
row) rather than on a measurement. The engine's standing caveat — *collision detection runs
pre-`tight_layout`, so it is an APPROXIMATION* — has this as its sharp edge: you cannot
simply fix it by measuring later.

---

## [0.8.1] — 2026-07-12 — `initial=` on the HITS iteration, **NOT tagged, NOT deployed**

A one-parameter fix, and the parameter is the whole point of a concept cell.

### Added

- **`hits_iterations(..., initial=None)`** — a starting vector, matching
  `pagerank_iterations`, which had taken one all along. The asymmetry was an
  **omission, not a design decision**, and it blocked the only thing worth showing
  about HITS: that the scores converge to the **same limit no matter where you start
  them**. Without a way to vary the start, Worksheet 6.1's stepper cell could only
  animate an iteration; it could not demonstrate the property. `hits_limit` forwards
  it too, so the claim can be *checked* and not merely asserted.
- **`_initial_vector(order, initial, default)`** — ONE shared resolver, now used by
  `hits_iterations`, `hits_limit`, `pagerank_iterations` and `pagerank_limit`. Same
  shape, same `Fraction` coercion (ints / floats / `'p/q'` strings / Fractions), same
  validation, for both algorithms. The two helpers cannot drift apart on this
  argument again, which is exactly how they came to differ in the first place.

### Changed

- A partial `initial` (one that omits a node) now **raises `ValueError`** naming the
  missing nodes, on *both* algorithms. It previously raised a bare `KeyError` from
  inside `pagerank_iterations`. An incomplete starting vector is an authoring
  mistake, not a request for defaults.
- `hits_limit`'s docstring now states plainly that **what it returns is an
  approximation, and has to be**: the HITS limit is an *eigenvector* and is generally
  **irrational** (on Fig 14.15 page C's limiting authority is exactly `sqrt(2) - 1`),
  so — unlike `pagerank_equilibrium`, which solves an exact rational linear system —
  the iteration never lands on a fixed point and the "have the vectors stopped
  moving?" check never fires on a real graph. **Two runs from different starts do not
  come back `==`.** They agree to within the residual (~1e-153 at the default
  `max_iter`), and the residual shrinks geometrically. Compare limits with a
  tolerance.

### Not changed — and proven so

- **Omitting `initial` reproduces 0.8.0 exactly**, including `state_0` and the `_raw`
  rows (`test_omitting_initial_reproduces_the_pre_0_8_1_output_exactly`).
- **Render regression: 723/723 figures BYTE-IDENTICAL** to 0.8.0 across all 12
  worksheet YAMLs (both seams — dispatch and concept cells). Baseline rendered from a
  real `cb7c6d0` worktree with `cs470_engine.plot_style.__file__` **asserted** to
  resolve there before a single figure was drawn — `PYTHONPATH` alone would have
  silently imported the working tree and compared 0.8.1 against itself. Run
  **unpinned** (`PYTHONHASHSEED=random`), twice per engine; both self-diffs identical,
  so the pass is not a masked non-determinism.
- `ENGINE_SYMBOLS` needs no update: `initial=` adds a **parameter**, not a public
  symbol, and `hits_iterations` / `hits_limit` were already on the frozen list. The
  drift test (`test_engine_symbols_covers_the_engine_surface`) confirms it.

### Fixed (a test that was lying)

- `test_hits_limit_is_independent_of_the_starting_vector` **never tested that**. It
  asserted the limit was nonnegative and summed to 1 — nothing about starting vectors,
  because there was no way to set one. A test named for the property that the missing
  parameter made untestable. Renamed to
  `test_hits_limit_settles_nonnegative_and_normalized`, and the property it claimed is
  now genuinely tested, from four different starting vectors on three figures, with
  the gap-shrinks-with-`max_iter` check that turns "they are close" into "they
  converge".

Tests: **39/39** (`tests/test_link_analysis.py`), 24/24 (`tests/test_figure_dispatch.py`).

---

## [0.8.0] — 2026-07-12 — built + proven, **NOT tagged, NOT deployed**

The Lesson 6 renderer/helper package: the blocking gate in front of L6 authoring.
Built as **parity**, not an L6 special case — L6 is the first of nine remaining
lessons and the first to use a directed graph, so a special case here would have
been paid for eight more times.

**Deliberately un-tagged and un-deployed.** `v0.7.0` remains the tagged, deployed
engine. L6 is not authored yet; tagging and image-baking are a separate step.

### Added

- **`draw_directed_graph` brought to annotation PARITY with `draw_graph`**
  (`plot_style.py`). It had none of the layers `draw_graph` grew across L4/L5. It
  now takes node-value annotations (**two rows** — hub *and* authority are two
  scores on one node), node highlighting, categorical node grouping, and
  `show_labels`. The placement machinery is **SHARED, not forked**:
  `_draw_node_annotations` is now the single place annotation happens, so 0.7.0's
  collision-aware angle-driven placement and conditional self-decoding row captions
  apply to directed figures without being reimplemented for them.
- **`link_analysis.py`** (new module) — `hits_iterations` / `hits_limit`;
  `pagerank_iterations` / `pagerank_limit` / `pagerank_equilibrium` /
  `is_pagerank_equilibrium`; `strongly_connected_components` / `giant_scc` /
  `bowtie_partition`; and the matrices `adjacency_matrix` / `flow_matrix` /
  `scaled_flow_matrix`. **Every value is an exact `Fraction`** — see below.
- **`draw_matrix`** — the generic matrix (bracketed) / iteration-table (booktabs)
  renderer. Nothing generic existed; `draw_payoff_matrix` and `draw_auction_table`
  are domain-specific. New figure kinds **`matrix`** and **`iteration_table`**, with
  rows **computed**, not typed.
- **Reciprocal-edge arcs.** A 2-cycle used to render as two arrowheads superimposed
  on ONE segment — indistinguishable from a single link. The two figures that need
  it (F⇄G's leak, A⇄B's oscillation) are the two carrying the lesson's key insights.
- **`figsize` + `value_format`** on figure specs.

### Changed — the figure dispatch now FAILS LOUDLY (`problems.py`)

- **An unknown figure-spec key RAISES.** The directed branch used to forward only
  `pos` and `labels`, so an author who wrote `directed: true` + `highlight_nodes`
  got **no highlight and no error**. Now: per-**renderer** allowlists, so `matching:`
  on a *directed* graph raises rather than evaporating. Also raises on an unknown
  `kind`, a dangling `ref`, a missing `image` path, an unknown `compute`, and
  `directed: false` on a link-analysis kind.
- **Reds nothing live** — all 11 worksheets still validate green.

### Fixed — three bugs the eyeball pass caught that the numbers did not

**All three were invisible to passing tests.** Second build running where looking at
the figures found what green tests missed.

- 🧨 **`bowtie_partition` was NON-DETERMINISTIC across processes.** It iterated a
  `set` of nodes, so the returned dict's KEY ORDER varied with Python's per-process
  hash seed — and the group palette is assigned in group-first-appearance order. **The
  bow-tie could come out a different color on every kernel start**, which from a
  screenshot reads as a content bug, not an engine bug. Now iterates `G.nodes()`.
  Verified under `PYTHONHASHSEED=random`.
- 🧨 **The collision search computed its label boxes against the wrong scale.**
  `_data_per_point` assumed **x** is always the binding dimension under equal aspect.
  On a TALL layout (Fig 14.16's two stacked columns) it is **y**, so every label box
  came out too small and the search declared a colliding figure clean. The symptom was
  diagnostic and backwards: giving the graph MORE vertical room made the collisions
  WORSE. Now takes the max of both ratios.
- **`_incident_angles` used `G.neighbors()` on a DiGraph** — which is **successors
  only**. An in-edge runs through a label just as surely as an out-edge, so labels were
  being placed on in-edges. Now unions predecessors. (Undirected is untouched:
  `neighbors()` there already means every incident edge — which is why the 681-figure
  byte-identity gate below still holds.)

### 🧨 DO NOT USE `nx.pagerank` / `nx.hits` — recorded so it is not re-litigated

E&K's **Basic** rule has no damping and sends a dangling node's rank **to itself**;
`nx.pagerank` implements only the **scaled** rule and sprays dangling mass
**uniformly**. **Measured divergence: 0.358** on a 3-node graph with one dangling node.

Worse, the Basic rule **does not always converge**. On (A⇄B, C→A) it oscillates with
period 2 forever. `nx.pagerank(alpha=1.0)` **raises `PowerIterationFailedConvergence`**
there — an error, not a finding — while at its default `alpha=0.85` it returns a
confident vector answering a *different question*. Either way the oscillation, which is
the worksheet's best item, is unavailable. `pagerank_limit` returns a **`PageRankLimit`**
object instead of a vector, because "there is no limit" is an *answer*, not an error:
`.converged`, `.limit` (`None`), `.period` (2), `.cycle`, `.iterations`.

**This is why every value is an exact `Fraction`.** Oscillation is detected by exact
vector equality against the orbit's history — `r³` **is** `r¹`, an identity, not a
tolerance judgment. With floats, "oscillating" and "converging too slowly to see" are
the same observation. **`period` (not `converged`) is what separates proven oscillation
(≥2) from a spent iteration budget (0)** — Fig 14.6 needs ~213 updates to settle and
would otherwise be libeled as non-convergent.

`networkx` is a **sanity check only**: on dangling-free graphs the scaled rule agrees
with `nx.pagerank(alpha=0.85)` to **<1e-9**. SCC is the one place the definitions
genuinely coincide, and is cross-checked against Tarjan.

### Verified

- **REGRESSION: 681 / 681 figures BYTE-IDENTICAL to 0.7.0.** Both render seams — the
  **YAML dispatch** (all 11 worksheets' problem figures) **and the concept cells** (84
  cells swept one-at-a-time over every control value, a path a dispatch-only harness
  would miss entirely). Run unpinned; both engines hash identically across two
  independent random hash seeds. Committed as **`tests/render_regression.py`** — 0.7.0's
  harness was ephemeral and had to be rewritten. *(Byte-identity also re-confirms 0.7.0's
  "0 collisions" claim: the new collision fallback is a detector, and it fires on none of
  the 681.)*
- **Chapter worked examples reproduce EXACTLY (56/56):** Fig 14.11 all four HITS vectors;
  Figs 14.15 / 14.16 all four each; Fig 14.6 both PageRank steps + the 4/13 equilibrium;
  Fig 14.8's drain to F=G=1/2; the 3-node period-2 cycle. Plus **E&K footnote 2 pinned**:
  at s = 0.8 / 0.85 / 0.9, F and G still take **54.8% / 61.4% / 70.2%** — scaling does
  **not** rescue a small network, the over-claim students reliably make.
- **Tests: 30/30** (`test_link_analysis.py`) + **24/24** (`test_figure_dispatch.py`), both
  standalone-runnable.
- **Eyeballed: 34 L6 figures** rendered through the real dispatch. **The scc2 erratum is
  pinned in a test**: OUT = **{4, 13}**, not the source key's {4, 8, 9, 13} (which puts 8
  and 9 in the SCC *and* downstream).

---

## 0.2 – 0.7.0

See the annotated tags and `CS_470_Redesign/CHANGELOG.md`.
