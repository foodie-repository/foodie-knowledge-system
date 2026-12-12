import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { render } from 'pele';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, '..');
const srcDir = path.join(repoRoot, 'diagrams', 'src');
const outDir = path.join(repoRoot, 'diagrams', 'svg');

const FONT_FAMILY = '"Pretendard", "Apple SD Gothic Neo", "Noto Sans KR", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
const FONT_FAMILY_MONO = '"JetBrains Mono", "SFMono-Regular", Menlo, Consolas, monospace';

/**
 * Ensures standalone SVGs (used via <img> in GitHub README or Marp)
 * have crisp built-in light/dark color-scheme defaults while still
 * allowing inline HTML containers to override --pele-* variables.
 */
function enhanceStandaloneSvg(svg) {
  const styleBlock = `<style>
svg.pele {
  color-scheme: light dark;
  --pele-bg: light-dark(#ffffff, #0f172a);
  --pele-fg: light-dark(#0f172a, #e2e8f0);
  --pele-muted: light-dark(#475569, #94a3b8);
  --pele-line: light-dark(#334155, #94a3b8);
  --pele-surface: light-dark(#f8fafc, #1e293b);
  --pele-surface-alt: light-dark(#f1f5f9, #162032);
  --pele-border: light-dark(#94a3b8, #475569);
  --pele-accent: light-dark(#2563eb, #60a5fa);
  background: var(--pele-bg);
  --pele-radius: 8px;
  border-radius: 8px;
}
.pele-node > :is(rect, path, polygon, ellipse) {
  stroke-width: 1.5;
}
.pele-node[data-id="H"] > rect,
.pele-node[data-id="HM"] > polygon,
.pele-node[data-id="D"] > path,
.pele-node[data-id="PID"] > rect {
  fill: light-dark(#e7f0ff, #172d55);
  stroke: var(--pele-accent);
  stroke-width: 2;
}
.pele-edge path:not(.pele-marker) {
  stroke-width: 1.6;
}
</style>`;
  if (svg.includes('<style>')) {
    return svg.replace('<style>', `${styleBlock}\n<style>`);
  }
  return svg.replace(/(<svg\b[^>]*>)/, `$1\n${styleBlock}`);
}

function renderOne(mmdSource, idPrefix) {
  const result = render(mmdSource, {
    fontFamily: FONT_FAMILY,
    fontFamilyMono: FONT_FAMILY_MONO,
    fontSize: 22,
    padding: 16,
    idPrefix,
    responsive: true,
  });
  return {
    ...result,
    svg: enhanceStandaloneSvg(result.svg),
  };
}

function checkMarkdown(mdPath) {
  const abs = path.resolve(mdPath);
  const text = fs.readFileSync(abs, 'utf8');
  const blocks = [...text.matchAll(/```mermaid\n([\s\S]*?)```/g)].map((m) => m[1]);
  if (blocks.length === 0) {
    console.log(`[check-md] No mermaid blocks in ${abs}`);
    return;
  }
  let ok = 0;
  for (let i = 0; i < blocks.length; i += 1) {
    const res = renderOne(blocks[i], `chk-${i + 1}`);
    ok += 1;
    console.log(`[check-md] Block ${i + 1}/${blocks.length}: OK (${res.type}, ${Math.round(res.width)}x${Math.round(res.height)})`);
  }
  console.log(`[check-md] All ${ok} blocks valid.`);
}

function buildAll() {
  fs.mkdirSync(outDir, { recursive: true });
  const files = fs.readdirSync(srcDir).filter((f) => f.endsWith('.mmd')).sort();
  if (files.length === 0) {
    throw new Error(`No .mmd files found in ${srcDir}`);
  }
  for (const file of files) {
    const stem = file.replace(/\.mmd$/, '');
    const source = fs.readFileSync(path.join(srcDir, file), 'utf8');
    const res = renderOne(source, `d-${stem}`);
    const target = path.join(outDir, `${stem}.svg`);
    fs.writeFileSync(target, res.svg, 'utf8');
    console.log(`[pele] ${file} -> diagrams/svg/${stem}.svg (${res.type}, ${Math.round(res.width)}x${Math.round(res.height)})`);
  }
}

const args = process.argv.slice(2);
if (args[0] === '--check-md' && args[1]) {
  checkMarkdown(args[1]);
} else {
  buildAll();
}
