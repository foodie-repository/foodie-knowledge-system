import { buildMotion } from './build-motion.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { marked } from 'marked';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, '..');
const forPages = process.argv.includes('--pages');
const distDir = path.join(repoRoot, forPages ? 'output/pages' : 'dist');
const svgSrcDir = path.join(repoRoot, 'diagrams', 'svg');
const svgDistDir = path.join(distDir, 'diagrams', 'svg');

fs.mkdirSync(svgDistDir, { recursive: true });

/* Copy Pele SVGs and shared CSS */
for (const file of fs.readdirSync(svgSrcDir)) {
  if (!file.endsWith('.svg')) continue;
  fs.copyFileSync(path.join(svgSrcDir, file), path.join(svgDistDir, file));
}
fs.copyFileSync(path.join(repoRoot, 'site', 'styles.css'), path.join(distDir, 'styles.css'));

fs.cpSync(path.join(repoRoot, 'diagrams/art'), path.join(distDir, 'diagrams/art'), { recursive: true });
buildMotion(repoRoot, distDir);

/* Reuse the film's clock and packaged narration for chapter links from the guide. */
const audio = fs.readFileSync(path.join(repoRoot, 'motion/knowledge-guide.m4a'));
const guide = fs.readFileSync(path.join(repoRoot, 'motion/knowledge-guide.html'), 'utf8')
  .replace("'knowledge-guide.m4a'", () => "'data:audio/mp4;base64," + audio.toString('base64') + "'")
  .replace('</body>', `<script>
function openChapter() {
  const match = location.hash.match(/^#chapter-(\\d+)$/);
  if (!match) return;
  const index = Number(match[1]) - 1;
  if (index >= 0 && index < chapters.length) jump(starts[index]);
}
player.addEventListener('loadedmetadata', openChapter);
window.addEventListener('hashchange', openChapter);
if (player.readyState >= 1) openChapter();
</script>
</body>`);
fs.writeFileSync(path.join(distDir, 'guide.html'), guide);

/* Build dist/index.html */
let indexHtml = fs.readFileSync(path.join(repoRoot, 'site', 'index.html'), 'utf8');
const hasPdf = !forPages && fs.existsSync(path.join(distDir, 'slides.pdf'));
const pdfSlot = hasPdf ? '<a class="btn" href="slides.pdf" download>슬라이드 PDF 내려받기</a>' : '';
indexHtml = indexHtml.replace('<!--PDF_LINK_SLOT-->', pdfSlot);
fs.writeFileSync(path.join(distDir, 'index.html'), indexHtml, 'utf8');

/* Build dist/interactive.html with inlined Pele SVGs */
function inlineSvg(name) {
  const raw = fs.readFileSync(path.join(svgSrcDir, name), 'utf8');
  return raw.replace(new RegExp('<style>[\\s\\S]*?<\\/style>'), '');
}

let interactiveHtml = fs.readFileSync(path.join(repoRoot, 'site', 'interactive.html'), 'utf8');
interactiveHtml = interactiveHtml
  .replace('<!--INLINE_SVG_PIPELINE-->', inlineSvg('02-storage-pipeline.svg'))
  .replace('<!--INLINE_SVG_CURATOR-->', inlineSvg('05-curator-loop.svg'));
fs.writeFileSync(path.join(distDir, 'interactive.html'), interactiveHtml, 'utf8');

/* Render docs/architecture.md to dist/architecture.html */
const archMd = fs.readFileSync(path.join(repoRoot, 'docs', 'architecture.md'), 'utf8')
  .replaceAll('../diagrams/', 'diagrams/');
let chapterCount = 0;
const archBody = marked.parse(archMd)
  .replace(/<p>영상 ([\d:]+–[\d:]+) · 슬라이드 ((\d+)(?:–\d+)?)<\/p>/g, (_, times, slides, first) => {
    const id = String(++chapterCount).padStart(2, '0');
    return `<p class="chapter-links"><a href="guide.html#chapter-${id}">영상 ${times}</a> · <a href="slides.html#${first}">슬라이드 ${slides}</a></p>`;
  })
  .replace(/<p><img src="diagrams\/art\/([^>]+)><\/p>/g, '<img class="story-art" src="diagrams/art/$1>')
  .replace(/<p>(<img [^>]+>)<\/p>/g, '<div class="diagram-viewport" tabindex="0">$1</div>');

if (chapterCount !== 16) throw new Error('Expected 16 film and slide references.');

const archPage = `<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <script>
    try {
      const saved = localStorage.getItem('color-scheme');
      if (saved === 'light' || saved === 'dark') {
        document.querySelector('meta[name="color-scheme"]').content = saved;
      }
    } catch {}
  </script>
  <title>해설 문서 · AI와 함께 일하는 사람을 위한 개인 지식 베이스</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231d4ed8'/%3E%3Ctext x='16' y='22' font-size='16' font-weight='700' text-anchor='middle' fill='white' font-family='sans-serif'%3EF%3C/text%3E%3C/svg%3E">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <a href="#main-content" class="skip-link visually-hidden">본문으로 건너뛰기</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="index.html">Foodie Knowledge System</a>
      <nav class="site-nav" aria-label="주요 페이지">
        <a href="index.html">개요</a>
        <a href="architecture.html" aria-current="page">해설 문서</a>
        <a href="interactive.html">단계별 보기</a>
        <a href="slides.html">슬라이드</a>
        <button type="button" class="theme-btn" id="theme-toggle" aria-label="색상 테마 전환">테마 전환</button>
      </nav>
    </div>
  </header>
  <main id="main-content" class="container" tabindex="-1">
    <article class="prose">
      ${archBody}
    </article>
  </main>
  <footer class="site-footer">
    <div class="container footer-inner">
      <span>Foodie Knowledge System · 아키텍처 해설 문서</span>
      <a href="interactive.html" style="color: var(--accent); font-weight: 700; text-decoration: none;">단계별로 보기 →</a>
    </div>
  </footer>
  <script>
    (() => {
      const meta = document.querySelector('meta[name="color-scheme"]');
      const btn = document.getElementById('theme-toggle');
      const mql = window.matchMedia('(prefers-color-scheme: dark)');
      function resolvedScheme() {
        if (meta.content === 'dark' || meta.content === 'light') return meta.content;
        return mql.matches ? 'dark' : 'light';
      }
      function updateLabel() {
        const cur = resolvedScheme();
        btn.textContent = cur === 'dark' ? '라이트 테마' : '다크 테마';
        btn.setAttribute('aria-label', cur === 'dark' ? '라이트 테마로 전환' : '다크 테마로 전환');
      }
      btn.addEventListener('click', () => {
        const target = resolvedScheme() === 'dark' ? 'light' : 'dark';
        const sys = mql.matches ? 'dark' : 'light';
        try {
          if (target === sys) {
            localStorage.removeItem('color-scheme');
            meta.content = 'light dark';
          } else {
            localStorage.setItem('color-scheme', target);
            meta.content = target;
          }
        } catch {
          meta.content = target;
        }
        updateLabel();
      });
      window.addEventListener('storage', (e) => {
        if (e.key === 'color-scheme') {
          meta.content = (e.newValue === 'light' || e.newValue === 'dark') ? e.newValue : 'light dark';
          updateLabel();
        }
      });
      mql.addEventListener('change', updateLabel);
      updateLabel();
    })();
  </script>
</body>
</html>`;

fs.writeFileSync(path.join(distDir, 'architecture.html'), archPage, 'utf8');
/* Resolve slide assets and keep Marp controls in the footer on widescreen displays. */
const slidesHtmlPath = path.join(distDir, 'slides.html');
if (!fs.existsSync(slidesHtmlPath)) throw new Error('Build the slides before the site.');
{
  const slidesHtml = fs.readFileSync(slidesHtmlPath, 'utf8')
    .replace('</head>', '<style>body[data-bespoke-view=""] .bespoke-marp-parent > .bespoke-marp-osc { bottom: 3px; padding: 4px 12px; }</style></head>')
    .replaceAll('src="..' + '/diagrams/', 'src="diagrams/');
  fs.writeFileSync(slidesHtmlPath, slidesHtml, 'utf8');
}

console.log('[site] Built HTML and SVGs in', path.relative(repoRoot, distDir));
