// Content validator. Runs as part of `npm run build` so a bad dataset fails
// the build. Enforces: permanent unique IDs, every level has an answer/hint/
// hint2/solution, 3-6 levels, valid difficulty, section membership, and that
// no hint leaks its answer. Section counts are warnings until FINAL=1.
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const FINAL = process.env.FINAL === '1';
const read = (p) => JSON.parse(readFileSync(path.join(ROOT, p), 'utf8'));

const catalog = read('src/data/catalog.json');
const errors = [];
const warnings = [];
const seenIds = new Set();
const ID_RE = /^[a-z]{2,4}-\d{3,}$/;

function numericStrings(ans) {
  const out = new Set();
  const push = (x) => {
    if (typeof x === 'number' && isFinite(x)) {
      out.add(String(x));
      out.add(String(parseFloat(x.toPrecision(6))));
    }
  };
  if (ans.type === 'decimal' || ans.type === 'integer') {
    push(ans.value);
    if (ans.display) {
      const m = ans.display.match(/-?\d+(?:\.\d+)?/g);
      if (m) m.forEach((s) => out.add(s));
    }
  } else if (ans.type === 'multi') {
    for (const p of ans.parts) numericStrings(p).forEach((s) => out.add(s));
  } else if (ans.type === 'vector') {
    for (const p of ans.components) numericStrings(p).forEach((s) => out.add(s));
  } else if (ans.type === 'choice') {
    if (ans.value) out.add(ans.value.toLowerCase());
  } else if (ans.type === 'boolean' || ans.type === 'expression') {
    if (ans.expr) out.add(ans.expr.toLowerCase().replace(/\s+/g, ''));
  } else if (ans.type === 'sequence') {
    if (ans.values) out.add(ans.values.join('').toLowerCase());
  } else if (ans.type === 'complexity') {
    if (ans.value) out.add(ans.value.toLowerCase().replace(/\s+/g, ''));
  }
  return out;
}

function containsAnswer(text, ans) {
  if (!text) return false;
  const lower = text.toLowerCase();
  const noSpace = lower.replace(/\s+/g, '');
  for (const s of numericStrings(ans)) {
    if (s.length === 0) continue;
    if (/^-?\d+(\.\d+)?$/.test(s)) {
      const esc = s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      // Ignore digits embedded in identifiers/subscripts (z_1, x1, h2).
      const re = new RegExp(`(?<![\\d.A-Za-z_])${esc}(?![\\d.])`);
      if (re.test(text)) return true;
    } else if (noSpace.includes(s.replace(/\s+/g, ''))) {
      return true;
    }
  }
  return false;
}

function checkAnswer(ans, where) {
  if (!ans || !ans.type) {
    errors.push(`${where}: missing answer`);
    return;
  }
  if (!ans.display) errors.push(`${where}: answer missing display`);
  if (ans.type === 'decimal' || ans.type === 'integer') {
    if (typeof ans.value !== 'number' || !isFinite(ans.value))
      errors.push(`${where}: answer missing numeric value`);
  } else if (ans.type === 'choice') {
    if (!ans.value || !Array.isArray(ans.options) || !ans.options.includes(ans.value))
      errors.push(`${where}: choice answer invalid`);
  } else if (ans.type === 'multi') {
    if (!Array.isArray(ans.parts) || ans.parts.length === 0)
      errors.push(`${where}: multi answer has no parts`);
    else ans.parts.forEach((p) => checkAnswer(p, `${where}[${p.key}]`));
  } else if (ans.type === 'vector') {
    if (!Array.isArray(ans.components) || ans.components.length === 0)
      errors.push(`${where}: vector has no components`);
    else ans.components.forEach((p) => checkAnswer(p, `${where}[${p.key}]`));
  } else if (ans.type === 'boolean' || ans.type === 'expression') {
    if (!ans.expr || typeof ans.expr !== 'string') errors.push(`${where}: missing expr`);
  } else if (ans.type === 'sequence') {
    if (!Array.isArray(ans.values) || ans.values.length === 0) errors.push(`${where}: missing values`);
  } else if (ans.type === 'complexity') {
    if (!ans.value) errors.push(`${where}: missing complexity value`);
  } else {
    errors.push(`${where}: unknown answer type "${ans.type}"`);
  }
}

for (const subj of catalog.subjects) {
  const data = read(`src/data/subjects/${subj.id}.json`);
  const sectionIds = new Set(subj.sections.map((s) => s.id));
  const counts = Object.fromEntries(subj.sections.map((s) => [s.id, 0]));
  const diff = { easy: 0, medium: 0, hard: 0 };

  for (const prob of data.problems) {
    const where = prob.id || '(no id)';
    if (!prob.id || !ID_RE.test(prob.id)) errors.push(`${where}: missing/malformed permanent ID`);
    if (seenIds.has(prob.id)) errors.push(`${where}: duplicate ID`);
    seenIds.add(prob.id);
    if (!prob.id.startsWith(subj.idPrefix + '-'))
      errors.push(`${where}: ID prefix must be "${subj.idPrefix}-"`);
    if (prob.subject !== subj.id) errors.push(`${where}: subject mismatch`);
    if (!sectionIds.has(prob.section)) errors.push(`${where}: unknown section "${prob.section}"`);
    else counts[prob.section]++;
    if (!['easy', 'medium', 'hard'].includes(prob.difficulty))
      errors.push(`${where}: invalid difficulty`);
    else diff[prob.difficulty]++;
    if (!prob.title) errors.push(`${where}: missing title`);
    if (!prob.statement) errors.push(`${where}: missing statement`);
    if (!Array.isArray(prob.levels) || prob.levels.length < 3 || prob.levels.length > 6)
      errors.push(`${where}: must have 3-6 levels (has ${prob.levels?.length})`);

    const levelIds = new Set();
    for (const lv of prob.levels ?? []) {
      const lw = `${where}/${lv.id || '?'}`;
      if (!lv.id) errors.push(`${lw}: missing level id`);
      if (levelIds.has(lv.id)) errors.push(`${lw}: duplicate level id`);
      levelIds.add(lv.id);
      if (!lv.question) errors.push(`${lw}: missing question`);
      if (!lv.hint) errors.push(`${lw}: missing hint`);
      if (!lv.hint2) errors.push(`${lw}: missing hint2`);
      if (!lv.solution) errors.push(`${lw}: missing solution`);
      checkAnswer(lv.answer, lw);
      if (containsAnswer(lv.hint, lv.answer) || containsAnswer(lv.hint2, lv.answer))
        errors.push(`${lw}: hint leaks the answer`);
    }
  }

  for (const sec of subj.sections) {
    const got = counts[sec.id];
    if (got !== sec.target) {
      const msg = `${subj.id}/${sec.id}: ${got}/${sec.target} problems`;
      if (FINAL) errors.push(msg);
      else warnings.push(msg);
    }
  }
  const total = data.problems.length;
  console.log(
    `${subj.name}: ${total}/${subj.target} problems ` +
      `(easy ${diff.easy}, medium ${diff.medium}, hard ${diff.hard})`
  );
}

if (warnings.length) {
  console.log(`\n${warnings.length} count warning(s) (allowed before final release):`);
  warnings.slice(0, 12).forEach((w) => console.log('  - ' + w));
  if (warnings.length > 12) console.log(`  ... and ${warnings.length - 12} more`);
}
if (errors.length) {
  console.error(`\nVALIDATION FAILED with ${errors.length} error(s):`);
  errors.forEach((e) => console.error('  ✗ ' + e));
  process.exit(1);
}
console.log('\nValidation passed');