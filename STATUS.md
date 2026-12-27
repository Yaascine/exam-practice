# STATUS

Honest counts. **Never claim 500 until all 500 exist and are verified.**

## Current state: Round 1 (platform + one reference per subject)

- Total verified problems: **5 / 500** (one per subject)
- App shell, hash routing, lazy subject loading, offline PWA, export/import: **done**
- Answer checker: decimal, integer, choice, multi, **boolean (truth tables),
  expression (sample points), sequence, complexity, vector** — **58 unit tests**
- Visuals: circuits (DC + small-signal), DLD (truth table, K-map, state diagram
  with clock), calculus (Fourier slider, Three.js curve/surface), DSA (array
  steps, graph, recursion tree, hash), AI (network, scatter)
- Features: question grid + filters, search, bookmarks, random unsolved,
  mistakes list (1/3/7-day spaced review), Exam Paper mode (timed, graded,
  section breakdown), Print/PDF (A4 question + solution papers, offline),
  formula sheet, scientific calculator, scratchpad, exam dates + daily target,
  XP + daily streak, boss levels
- Reference problems (all independently verified):
  - `mic-001` NMOS divider bias — Python solver + ngspice PASS
  - `dld-001` majority voting — exhaustive truth table + prime implicants PASS
  - `calc-001` Fourier of f(x)=x — numerical integration PASS
  - `dsa-001` BFS order/distances — real BFS PASS
  - `aim-001` forward pass + gradient — finite differences PASS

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

### Digital Logic Design — 1 / 100 (dld-adders 1/10; rest 0)
### Multivariable Calculus — 1 / 100 (calc-fourier-series 1/14; rest 0)
### Data Structures & Algorithms — 1 / 100 (dsa-graphs-intro 1/12; rest 0)
### AI & Machine Learning — 1 / 100 (aim-neural-nets 1/18; rest 0)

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
Home cards + progress bars + exam dates, subject/section pages, question grid
with filters, search, bookmarks, random unsolved, problem page with level flow,
hints (2-stage), show-solution (confirm), skip level/problem, prev/next,
close-answer checking with mistake detection, prefix dropdown + live preview,
mistakes list with spaced review, Exam Paper mode, Print/PDF, formula sheet,
calculator, scratchpad, light/dark, keyboard (Enter/H/N), XP + daily streak,
boss levels, progress export/import, report-a-mistake.

## Features not yet built
- New-numbers regeneration (needs per-problem parameter generators).
- DLD gate schematic + timing diagram visuals (truth table/K-map/state done).
- Boss animations / stars beyond XP+streak (deliberately low-key).

## Known limitations
- Only the `nmos-divider-bias` circuit is drawn; other circuits need symbols
  added to the renderer as their problems are written.
- Content is far from 100/subject; counts above are honest.