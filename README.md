# ⚡ Course Game — Exam Practice

**Live:** https://yaascine.github.io/exam-practice/

An interactive exam-practice site for an Electrical Engineering student. Each
problem is a scenario you crack **level by level** — like a good exam paper, but
instant feedback, free hints, and nothing ever locked.

> **Status: early access.** The app and its problems are live, with every answer
> verified. Content is being added in verified rounds — **152 / 500 problems** so
> far. See [`STATUS.md`](STATUS.md) for exact per-section counts. This README
> never claims more than is actually shipped.

## Subjects (5 × 100 problems planned)

- **Microelectronics** — Razavi-style BJT/MOS amplifiers
- **Digital Logic Design** — Mano-style combinational + sequential logic
- **Multivariable Calculus** — vector calculus, integral theorems, Fourier
- **Data Structures & Algorithms** — C++ snippets
- **AI & Machine Learning** — small hand calculations

## How a problem works

- 3–6 linked levels; later levels use the **exact** earlier value.
- **Close answers count** (3% for decimals; exact for integers/binary; equivalent
  forms for expressions). A prefix dropdown + live "Read as 0.5 mA" preview.
- **Wrong answer?** It tells you the *kind* of mistake (sign, prefix, wrong root,
  inverted ratio) without revealing the answer. Unlimited tries.
- **Hint** on every level (a second click names the formula). **Show solution**
  with confirmation. **Skip level / skip problem / prev / next** always visible.
- Keyboard: `Enter` check, `H` hint, `N` next.

## Features live now

Home progress cards + exam dates with a daily target · subject/section pages ·
**question grid** with section/difficulty/status filters · **search** ·
**bookmarks** · **random unsolved** · level flow with mistake detection ·
**mistakes list** with 1/3/7-day spaced review · **Exam Paper mode** (timed, no
hints, graded at the end with a weak-section breakdown) · **Print/PDF** (clean A4
question paper + separate solution paper, fully offline) · **formula sheet** ·
**scientific calculator** · **scratchpad** · light/dark · phone-first responsive ·
offline after first visit (PWA) · progress export/import · XP + daily streak ·
boss levels · report-a-mistake (prefilled GitHub issue).

## Visuals

Circuits (SVG symbol library, DC + small-signal views) · DLD truth tables,
K-maps, state diagrams with a clock button, interactive gate schematics, timing
diagrams · calculus Fourier partial-sum slider and rotatable Three.js
curves/surfaces · DSA step-through arrays, graphs, recursion trees, hash tables ·
AI networks with edge weights and scatter/cluster plots. Visuals never reveal an
unanswered level.

## Screenshots

| Desktop | Phone |
|---|---|
| ![Problem on desktop](docs/screenshots/problem-desktop.png) | ![Problem on phone](docs/screenshots/problem-phone.png) |

![Home on phone](docs/screenshots/home-phone.png)

_(A short demo GIF will be added in the final pass.)_

## Tech

Vite + React + TypeScript · KaTeX for maths · SVG for circuits · hash routing ·
lazy-loaded subject content · offline PWA. No server, login, API key or AI at
runtime. All dependencies are permissively licensed (MIT).

## Develop

```bash
npm install
npm run dev        # local dev server
npm test           # answer-checker unit tests (41)
npm run verify     # independent per-problem solvers (Python + ngspice)
npm run validate   # content validator (IDs, hints, solutions, counts)
npm run build      # validate + typecheck + bundle
```

## Adding content

Content is fully separate from code. Adding a course next semester needs **no
code changes** — see [`ADDING_A_COURSE.md`](ADDING_A_COURSE.md), the
[`schema`](schema/problem.schema.json) and the [`template`](templates/problem.template.json).

Every answer is verified by code before it ships; anything uncertain is listed in
[`NEEDS_REVIEW.md`](NEEDS_REVIEW.md).

## Licence

[MIT](LICENSE). Original problems — not copied from textbooks, slides or past papers.