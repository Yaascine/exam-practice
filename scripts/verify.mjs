// Runs every independent verification script in scripts/verify/.
import { readdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), 'verify');
const scripts = readdirSync(dir).filter((f) => f.endsWith('.py')).sort();
let failed = false;
for (const s of scripts) {
  console.log(`\n=== verify/${s} ===`);
  const r = spawnSync('python3', [path.join(dir, s)], { stdio: 'inherit' });
  if (r.status !== 0) failed = true;
}
if (failed) {
  console.error('\nVerification FAILED');
  process.exit(1);
}
console.log('\nAll verification scripts passed');