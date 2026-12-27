# Adding a course (no code changes)

All content lives in data files, separate from the code. Adding a subject or a
whole semester next term needs **only JSON edits** — no TypeScript changes.

## How loading works

`src/data/catalog.json` lists semesters, subjects and sections (with target
counts). Each subject's problems live in `src/data/subjects/<subject-id>.json`.
The app loads a subject's file **only when it is opened** (`src/data/index.ts`
uses a dynamic `import()`), so adding a file there is picked up automatically at
build time. Nothing else needs editing.

## Add a problem to an existing subject

1. Copy `templates/problem.template.json`.
2. Give it a **permanent ID**: `<subject-prefix>-<number>`, e.g. `mic-002`.
   The prefix must match the subject's `idPrefix` in `catalog.json`. Never reuse
   or rename an ID once shipped — saved progress is keyed by it.
3. Set `subject`, `section` (must exist in the catalog), `number` (order within
   the section, easy → hard), `difficulty`, `statement`, `given`, `assumptions`.
4. Write **3–6 linked levels**. Each level needs `question`, `answer`, `hint`,
   `hint2`, `solution`. Later levels use the exact earlier value.
5. Hints must **not** contain the answer. `hint2` may name a formula but must not
   substitute numbers. The validator rejects leaks.
6. Add the object to the subject file's `problems` array.

## Add a new subject

1. In `catalog.json`, add an entry to `subjects` with `id`, `idPrefix`, `name`,
   `short`, `color`, `blurb`, `target` (100), and a `sections` array whose
   `target` counts sum to 100.
2. Add the subject `id` to the relevant semester's `subjects` list.
3. Create `src/data/subjects/<id>.json` as `{ "problems": [] }` and fill it in.

## Add a new semester

Add an object to `catalog.json` → `semesters` with `id`, `name`, and the list of
subject ids. Reuse existing subjects or add new ones as above.

## Answer types

See `schema/problem.schema.json` for the full contract.

- `decimal` — SI base-unit `value`, optional `unit`, `rel` (default 0.03) or
  `abs` tolerance for near-zero, `display`, optional `mistakes` detectors.
- `integer` — exact; optional `width` for binary/BCD digit counts.
- `choice` — `value` + `options` (case-insensitive).
- `multi` — several named `parts`, each a decimal/integer/choice/expression.
- `boolean` — `expr` (single-letter vars, juxtaposition=AND, `'`=NOT, `+`=OR,
  `^`=XOR); checked by full truth-table equivalence. `minimal`+`literals` also
  checks the literal count.
- `expression` — `expr` in `variables`; checked by value agreement at many
  sample points (optional per-var `domain`).
- `sequence` — `values` (exact order, flexible separators); `alternatives` for
  valid tie orders.
- `complexity` — `value` like `O(n log n)`; accepts `lg`/`log2`/`ln`, `n²`/`n*n`,
  `Θ`/`Ω`.
- `vector` — `components`, each a decimal/expression/integer; per-component
  feedback names the wrong one.

## Visual kinds (optional `visual` field)

- `{type:'circuit', circuit}` — named circuits: `nmos-divider-bias` (with
  small-signal toggle), `ce-stage`. **Or `circuit:'generic'`** for any topology,
  drawn from data by `src/components/circuit/GenericCircuit.tsx`:
  `{type:'circuit', circuit:'generic', w:440, h:320, wires:[[[x,y],...],...],
  parts:[...], labels:[{x,y,t,a?,accent?,size?}]}`. Parts:
  `{k:'res',x1,y1,x2,y2}`, `{k:'cap',x,y,o}`, `{k:'nmos'|'npn'|'pnp',x,y}`,
  `{k:'isrc',x,y,o,dir}`, `{k:'vsrc',x,y}`, `{k:'opamp',x,y}`, `{k:'gnd',x,y}`,
  `{k:'vdd',x,y}`, `{k:'dot',x,y}`, `{k:'term',x,y}`. Transistor drain/collector
  lead exits at `(x+40,y-24)`, source/emitter at `(x+40,y+24)`; op-amp − input at
  `(x-34,y-14)`, + at `(x-34,y+14)`, output at `(x+38,y)`. See `mic-020` for a
  worked example. Supply top, ground bottom, signal left→right; no overlaps.
- `{type:'dld', kind}` — `truth-table` (vars, rows, outputs, revealLevel),
  `kmap` (vars 2/3/4, minterms, dontcares, groups, revealLevel), `state-diagram`
  (states, transitions, inputSequence, start), `gates` (inputs, gates, output),
  `timing` (signals).
- `{type:'calculus', kind}` — `fourier` (period, a0, an, bn, fn, xRange),
  `surface3d` (fn, xRange, yRange), `curve3d` (rx, ry, rz, tRange),
  `plot2d` (fns:[{expr,color?}], xRange), `vectorfield2d` (P, Q, xRange, yRange,
  grid?).
- `{type:'dsa', kind}` — `array` (steps, revealLevel), `graph` (nodes, edges,
  order, revealLevel), `recursion-tree` (tree), `hash` (buckets, entries).
- `{type:'ai', kind}` — `network` (layers, weights, values, labels, revealLevel),
  `scatter` (points, centroids, revealLevel).

`revealLevel` hides the answer-bearing part of a visual until that level is
solved, so a visual never gives away an unanswered level.

## Verify before shipping

```bash
npm test          # answer-checker unit tests
npm run verify    # independent per-problem solvers in scripts/verify/
npm run validate  # IDs, hints, solutions, counts (counts warn until FINAL=1)
npm run build     # validate + typecheck + bundle (fails on any content error)
```

For a new problem, add an independent solver to `scripts/verify/` that re-derives
the answers from the parameters (do **not** just re-run the same formula). Use
ngspice for circuits, exhaustive truth tables / Icarus Verilog for DLD, SymPy +
numerical integration for calculus, real implementations for DSA, NumPy with
finite-difference gradient checks for AI. List anything you are unsure of in
`NEEDS_REVIEW.md`.

At final release, run `FINAL=1 npm run validate` — section counts must then match
exactly or the build fails.