# Build prompt: Course Game

You are building an exam-practice website for an Electrical Engineering student. It should feel like solving a good exam paper, but interactive: each problem is a scenario, and the student cracks it level by level. Work autonomously, except where this prompt says STOP.

## 1. Non-negotiables

- 5 subjects x 100 problems = 500 problems. A level is NOT a problem. Each problem has 3-6 linked levels.
- Example: one MOSFET circuit is one problem. Its levels are gate voltage, drain current, V_DS and region, g_m, gain.
- Static site on GitHub Pages. No server, login, API key or AI at runtime. Works offline after the first visit.
- Everything is reachable at any time. Nothing is ever locked.
- Close answers are accepted (section 5).
- Every answer is verified by code before it ships (section 9).
- Correct content matters more than features. Never pad the count with near-copies: at most 2 problems per subject may share the same structure with different numbers.
- All questions must be original. Do not copy them from textbooks, slides or past papers.

## 2. Tech

Vite, React, TypeScript, KaTeX for maths, SVG for circuits, logic and graphs, Three.js for 3D. Hash routing so links work on GitHub Pages. Load each subject's content only when it is opened. Check that all licences allow public use.

Structure: Semester > Subject > Section > Problem > Level. Content lives in data files, fully separate from the code. Adding a course next semester must need no code changes. Provide a schema, a validator (`npm run validate`), a template and `ADDING_A_COURSE.md`.

Give every problem a permanent ID so saved progress survives updates.

## 3. Subjects, sections and problem counts

Each section gets its own page with its own problems. If I attach slides, follow their notation and methods.

### Microelectronics (100), Razavi-style, Ch. 5, 7, 8
| Section | Problems |
|---|---|
| BJT small-signal model, Early effect, saturation | 12 |
| Input/output impedance, DC analysis, operating point design | 12 |
| Common-emitter stage | 8 |
| CE with emitter degeneration, CE with biasing | 12 |
| Common-base stage | 8 |
| Emitter follower | 8 |
| Bipolar vs MOS, MOS biasing, current sources | 10 |
| CS core, current-source load, diode-connected load | 10 |
| CS with source degeneration, CS with biasing | 8 |
| Source follower | 5 |
| Common-gate stage, comparison of CMOS topologies | 4 |
| Op-amp as a black box: general considerations | 3 |

### Digital Logic Design (100), Mano-style, Ch. 4-6
| Section | Problems |
|---|---|
| Decimal adder, binary multiplier, magnitude comparator | 10 |
| Decoders and demultiplexers | 8 |
| Encoders | 5 |
| Multiplexers and tri-state gates | 9 |
| Latches | 6 |
| Flip-flops and flip-flop conversion | 10 |
| Clocked sequential analysis with D, JK and T flip-flops | 12 |
| Mealy and Moore models, conversion | 7 |
| State reduction (row matching, implication table), state assignment | 6 |
| Sequential design with D, JK and T flip-flops, sequence detectors | 12 |
| Registers, shift registers, serial addition, universal shift register | 6 |
| Ripple, synchronous, BCD, ring and Johnson counters, unused states | 7 |
| Introduction to ALU and FPGA | 2 |

Use lab topics as scenarios where they fit: Excess-3 to Gray conversion, voting machine, BCD to 7-segment, and short Verilog reading or fill-in tasks.

### Multivariable Calculus (100)
| Section | Problems |
|---|---|
| Gradient, directional derivative, arc length, T/N/B, curvature, torsion | 12 |
| Divergence and curl | 8 |
| Smooth curves, line integrals, path independence | 12 |
| Double integrals, moment of inertia | 9 |
| Green's theorem in the plane | 9 |
| Surfaces, surface integrals, Stokes's theorem | 14 |
| Triple integrals, Gauss's divergence theorem | 13 |
| Fourier series: arbitrary period, even/odd, half-range expansions | 14 |
| Fourier integrals and Fourier transform | 9 |

State the Fourier transform convention in every question that uses one.

### Data Structures and Algorithms (100)
| Section | Problems |
|---|---|
| Sorting algorithms I | 14 |
| Sorting algorithms II | 14 |
| Introduction to graphs | 12 |
| Search operations | 12 |
| Hash tables | 14 |
| Recursion | 12 |
| Spanning trees and shortest paths | 14 |
| Running time, function growth, parallelism | 8 |

Code snippets are in C++. Assume Sorting I means the elementary sorts and Sorting II the divide-and-conquer and heap sorts, unless my slides differ.

### AI and Machine Learning (100)
| Section | Problems |
|---|---|
| Ensemble learning, random forests, bagging, boosting | 18 |
| Neural networks: neurons, layers, activations | 18 |
| Clustering and PCA | 18 |
| Backpropagation and optimisation issues | 20 |
| Deep learning, generative AI, large language models | 14 |
| Responsible and explainable AI | 12 |

Prefer small hand calculations: a forward pass, one gradient step, one k-means iteration, a vote count, a fairness metric.

### Difficulty and style
Per subject: about 30 easy, 40 medium, 30 hard. Order each section from easy to hard. Mostly calculate, derive, trace or design. No more than 10% multiple choice, except Responsible AI. Each question states every assumption it needs, for example V_T = 26 mV, V_BE = 0.7 V, neglect r_o, or which vertex to visit first in a tie.

## 4. How a problem works

Screen layout: problem statement and given values, visual (if any), current level, answer box. Completed levels stay visible above, with their answers.

1. Correct answer: show the exact value, light it up on the visual, open the next level.
2. Wrong answer: say what kind of mistake it looks like when that can be detected (sign, prefix, unit, wrong region, inverted ratio). Do not reveal the answer. Unlimited tries.
3. **Hint button on every level.** One or two short sentences pointing to the idea, law or next step. It must never contain the answer or a line that makes it obvious. A second click may name the formula, without substituting numbers.
4. **Show solution button**, with a confirmation. Gives full working in exam style.
5. **Skip level button.** Shows the value needed for later levels, marks this one as skipped, and moves on.
6. **Skip problem, Previous and Next buttons**, always visible.
7. Later levels use the exact earlier value, never the student's rounded one.

## 5. Answers

### Input
- An empty text box, with a prefix dropdown beside it: p, n, µ, m, none, k, M, G. The base unit is shown next to it, such as A, V, Ω, S, F or s.
- Also accept the prefix or unit typed in the box: `0.5m`, `0.5 mA`, `500u`, `500 µA`, `0.0005`, `5e-4`. If the box and dropdown both give a prefix, use the typed one and show how it was read.
- `m` and `M` are different. Also accept `Meg` for mega and `u` for µ.
- Always show a live preview: "Read as 0.5 mA".
- Accept fractions, `pi`, `sqrt()`, `e^`, and scientific notation.
- Never show or preselect the correct prefix. If the number is right but the prefix is wrong, say "Check your prefix".

### Checking
| Type | Rule |
|---|---|
| Decimal | Accept within 3%. For 1.3333..., accept 4/3, 1.333, 1.33 and 1.3 |
| Zero or near zero | Absolute tolerance set per question |
| Integers, counts, binary, hex, BCD | Exact. Ignore spaces and leading zeros unless the width matters |
| Boolean expression | Accept any equivalent form, by comparing full truth tables. If a minimal form is asked for, also check the literal count |
| Maths expression | Accept equivalent forms, by comparing values at many safe sample points |
| Vectors | Check each component, and say which one is wrong |
| Sequences, traversals, arrays | Exact order, with flexible separators. Accept every valid answer if ties are allowed |
| Complexity | Accept equivalent forms, such as O(n log n) and O(n lg n) |

Reject wrong signs. If a common mistake would fall inside the 3% tolerance, change the numbers. The checker needs thorough unit tests, including empty and malformed input. Never use `eval`.

## 6. Visuals

A problem may have a visual or none. Add one only when it helps, but use one for most circuit problems.

Style: clean, simple, lots of space, thin consistent lines, one accent colour, readable on a phone, light and dark mode.

- **Circuits:** build one reusable SVG symbol library and draw every schematic from data. Standard symbols, straight orthogonal wires on a grid, supply at the top, ground at the bottom, signal left to right. Dots only where wires connect. Labels must never overlap wires or each other. Solved voltages and currents appear on the circuit. Offer a small-signal view where relevant.
- **DLD:** clickable gates and inputs, truth tables, K-maps, state diagrams and tables, timing diagrams, and a clock button that steps flip-flops and counters.
- **Calculus:** rotatable 3D curves, surfaces, normals and vector fields. For Fourier series, a slider for the number of terms.
- **DSA:** step-by-step arrays, hash tables, recursion trees and graphs.
- **AI:** small networks with values on the edges, scatter plots, decision regions.

A visual must not give away an unanswered level. Add text descriptions for accessibility.

## 7. Navigation and progress

- **Home:** a card for each subject with a progress bar, solved / 100, and a Continue button.
- **Subject page:** overall progress bar plus one for each section.
- **Show all questions button:** a grid of all 100 numbered problems, grouped by section and coloured by status: new, in progress, solved, solved with help, skipped. Click any to jump there. Filter by section, difficulty and status. Use icons as well as colour.
- Search, bookmarks, and "Random unsolved".
- Track levels and problems separately. Skipped and revealed problems do not count as solved, but can be redone.

## 8. Practice features

- **Exam Paper mode:** choose subject, sections, length and time. Works like a real paper: no hints, answers checked only at the end, marks per part, then full solutions and a breakdown of weak sections.
- **Print / PDF:** a clean A4 question paper with working space, and a separate solution paper.
- **Mistakes list:** collects wrong, revealed and skipped problems. Brings them back after 1, 3 and 7 days.
- **New numbers:** for suitable problems, regenerate the values within ranges that stay valid, for example a transistor that stays in the intended region.
- **Formula sheet** for each section, scientific calculator, and a scratchpad.
- Light game elements: stars, XP, a daily streak, and a boss level on hard problems. No loud animations, and never block studying.
- **Exam dates:** I enter them, and the home page shows days left and suggests how many problems to do per day.
- Progress saves on the device, with export and import to a file.
- **Report a mistake** button that opens a prefilled GitHub issue containing the problem ID.
- Phone first, with full keyboard support on desktop: Enter to check, H for hint, N for next.

## 9. Verification

Store each problem's answers together with a separate verification script. Do not check an answer by running the same formula twice.

- Microelectronics: independent numerical solving, plus ngspice where models match. Always check the operating region.
- DLD: exhaustive truth tables and state simulation; Icarus Verilog for Verilog.
- Calculus: SymPy plus numerical integration. For the theorems, compute both sides.
- DSA: run real implementations.
- AI: NumPy, with gradients checked by finite differences.
- Conceptual questions: a second careful review. List any you are unsure of in `NEEDS_REVIEW.md`.

Fix or delete anything that fails. The build must fail if any answer, hint, solution or ID is missing, if section counts are wrong at final release, or if a hint contains the answer. Render every visual and inspect it for overlaps at phone and desktop widths.

## 10. Reference problem

Build this first. All other problems should match its quality.

**Given:** NMOS with voltage-divider bias. V_DD = 10 V, R1 = 6 MΩ (V_DD to gate), R2 = 4 MΩ (gate to ground), R_D = 6 kΩ, R_S = 4 kΩ fully bypassed for AC. V_t = 1 V, µnCox(W/L) = 1 mA/V², I_D = ½ µnCox(W/L)(V_GS - V_t)². Neglect r_o. No external load.

| Level | Question | Answer | Hint |
|---|---|---|---|
| 1 | Gate voltage | 4 V | No current enters the gate, so what do R1 and R2 form? |
| 2 | Drain current | 0.5 mA | V_S depends on I_D. You will get two roots, so test each one. |
| 3 | V_DS and region | 5 V, saturation | Find both the drain and source voltages first, then compare with the overdrive. |
| 4 | g_m | 1 mS | It depends on the overdrive voltage you already know. |
| 5 | Voltage gain v_out/v_in | -6 | What does the bypass capacitor do to R_S for AC? Mind the sign. |
| Boss | Largest R_D that keeps saturation | 14 kΩ | How low can the drain go relative to the gate? |

The other root in level 2 is 1.125 mA. It gives V_GS = -0.5 V, so reject it with a helpful message.

## 11. Order of work

1. App shell, answer checker with tests, circuit renderer, and the reference problem.
2. Deploy to GitHub Pages. **STOP and give me the link to review.**
3. After I approve: one strong problem for each of the other four subjects, to prove their visuals and answer types. Then continue without stopping.
4. Add content in rounds of 10 problems per subject, spread across sections. Verify, commit, push and deploy after each round.
5. From round 2, build the features in this order: question grid and progress, mistakes list, Exam Paper mode and PDF, then the rest.
6. Final pass: check all links, visuals, counts and phone layout.

My credits end today, so the site must be usable after every round. Keep `STATUS.md` updated with verified counts per section and what to do next, so another agent can continue. Report honest counts. Never claim 500 if some are missing or unverified.

If time runs short, drop game elements and animations first. Never drop verification, hints or solutions.

## 12. Done means

- 100 verified problems per subject, matching the section counts
- Every level has a hint and a full solution
- Skip, jump, the question grid, progress bars and close-answer checking all work on a phone
- README with a live link, screenshots, a GIF and a licence
