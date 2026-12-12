import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, '..');

const TEXT_EXTS = new Set(['.md', '.mmd', '.svg', '.html', '.css', '.js', '.mjs', '.yml', '.yaml', '.json', '.py', '.txt']);
const SKIP_DIRS = new Set(['node_modules', '.git']);
const SKIP_FILES = new Set(['.privacy-deny.local.txt']);

/* Generic structural patterns that must never leak into a public architecture repo. */
const GENERIC_PATTERNS = [
  { name: 'macOS home path', regex: new RegExp('\\x2fUsers\\x2f[A-Za-z0-9._-]+', 'g') },
  { name: 'macOS Library path', regex: new RegExp('~\\x2fLibrary\\x2fApplication Support', 'gi') },
  { name: 'private mapping file', regex: new RegExp('projects\\.local\\.yaml', 'gi') },
  { name: 'private local views dir', regex: new RegExp('\\blocal\\x2dviews\\b', 'gi') },
  { name: 'private db folder name', regex: new RegExp('\\bFoodie\\x4demory\\b', 'g') },
  { name: 'api key pattern', regex: new RegExp('\\b(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,})\\b', 'g') },
];

/* Optional gitignored local denylist for personal project names or counts. */
const denyFile = process.env.PRIVACY_DENY_FILE || path.join(repoRoot, '.privacy-deny.local.txt');
const localTerms = [];
if (fs.existsSync(denyFile)) {
  const lines = fs.readFileSync(denyFile, 'utf8').split(/\r?\n/);
  for (const raw of lines) {
    const term = raw.trim();
    if (!term || term.startsWith('#')) continue;
    localTerms.push(term);
  }
}

function walk(dir, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (SKIP_DIRS.has(entry.name)) continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walk(full, out);
    } else if (entry.isFile()) {
      if (SKIP_FILES.has(entry.name)) continue;
      if (entry.name === '.gitignore' || TEXT_EXTS.has(path.extname(entry.name).toLowerCase())) {
        out.push(full);
      }
    }
  }
  return out;
}

const files = walk(repoRoot);
const findings = [];

for (const file of files) {
  const rel = path.relative(repoRoot, file);
  const text = fs.readFileSync(file, 'utf8');
  for (const pat of GENERIC_PATTERNS) {
    pat.regex.lastIndex = 0;
    const m = pat.regex.exec(text);
    if (m) {
      findings.push({ file: rel, rule: pat.name });
    }
  }
  for (const term of localTerms) {
    if (text.toLowerCase().includes(term.toLowerCase())) {
      findings.push({ file: rel, rule: 'local-denylist' });
    }
  }
}

console.log(`[privacy] Scanned ${files.length} files (generic rules=${GENERIC_PATTERNS.length}, local terms=${localTerms.length}).`);
if (findings.length > 0) {
  console.error('[privacy] FAILED — potential private data leakage detected:');
  for (const f of findings) {
    console.error(`  - ${f.file}: [${f.rule}]`);
  }
  process.exit(1);
}
console.log('[privacy] PASS — 0 findings.');
