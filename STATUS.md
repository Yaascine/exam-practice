# STATUS

Honest counts. **Never claim 500 until all 500 exist and are verified.**

## Current state: Round 0 (reference problem) — deployed for review

- Total verified problems: **1 / 500**
- App shell, answer checker (41 unit tests), circuit renderer, hash routing,
  lazy subject loading, offline PWA, progress export/import: **done**
- Reference problem `mic-001` (6 levels incl. boss): **done & verified**
  - Independent Python solver: all 6 levels PASS
  - ngspice LEVEL=1 cross-check: V_G, V_D, V_S, I_D PASS

## Verified counts per section

### Microelectronics — 1 / 100
| Section | Verified / Target |
|---|---|
| BJT small-signal model, Early effect, saturation | 0 / 12 |
| Input/output impedance, DC analysis, operating point design | 0 / 12 |
| Common-emitter stage | 0 / 8 |
| CE with emitter degeneration, CE with biasing | 0 / 12 |
| Common-base stage | 0 / 8 |
| Emitter follower | 0 / 8 |
| Bipolar vs MOS, MOS biasing, current sources | **1 / 10** |
| CS core, current-source load, diode-connected load | 0 / 10 |
| CS with source degeneration, CS with biasing | 0 / 8 |
| Source follower | 0 / 5 |
| Common-gate stage, comparison of CMOS topologies | 0 / 4 |
| Op-amp as a black box: general considerations | 0 / 3 |

### Digital Logic Design — 0 / 100 (all 13 sections 0)
### Multivariable Calculus — 0 / 100 (all 9 sections 0)
### Data Structures & Algorithms — 0 / 100 (all 8 sections 0)
### AI & Machine Learning — 0 / 100 (all 6 sections 0)

## What to do next (per the build prompt's order of work)

1. ✅ App shell, checker + tests, circuit renderer, reference problem.
2. ✅ Deploy to GitHub Pages. **STOP — awaiting user review of the link.**
3. After approval: one strong problem for each of the other four subjects
   (`dld-001`, `calc-001`, `dsa-001`, `aim-001`) to prove their visuals and
   answer types. Then continue without stopping.
4. Add content in rounds of 10 problems per subject, spread across sections.
   Verify, commit, push, deploy after each round. Keep this file updated.
5. From round 2, build features in order: question grid + progress, mistakes
   list, Exam Paper mode + PDF, then the rest (search, bookmarks, random
   unsolved, new-numbers, formula sheet, calculator, scratchpad, exam dates,
   game elements).
6. Final pass: links, visuals, counts, phone layout. `FINAL=1 npm run validate`.

## Features present now
Home cards + progress bars, subject/section pages, problem page with level flow,
hints (2-stage), show-solution (confirm), skip level/problem, prev/next,
close-answer checking with mistake detection, prefix dropdown + live preview,
light/dark, keyboard (Enter/H/N), XP, progress export/import, report-a-mistake.

## Features not yet built (later rounds)
Question grid, search, bookmarks, random unsolved, mistakes list with spaced
repetition, Exam Paper mode, Print/PDF, new-numbers regeneration, formula sheet,
calculator, scratchpad, exam dates, daily streak, boss animations.

## Known limitations
- Only the `nmos-divider-bias` circuit is drawn; other circuits need symbols
  added to the renderer as their problems are written.
- Answer types implemented: decimal, integer, choice, multi. Boolean-expression,
  maths-expression, vector, sequence and complexity checkers come with the
  DLD/calculus/DSA rounds.