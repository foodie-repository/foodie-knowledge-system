"""Render the guide's original Canvas artwork without player or caption overlays."""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'diagrams' / 'art'
# Name, scene time in six-unit cues, drawing, bounds in the guide's design space.
art = [
    ('desk', 4, 'workbench(false)', (216, 229, 1168, 475)),
    ('scattered', 10, 'workbench(false)', (95, 210, 1410, 485)),
    ('find', 5, 'sheet(210,220,1.5,blue); sheet(289,257,1.52,teal,2)', (0, 0, 520, 490)),
    ('dates', 5, 'deadlines()', (161, 193, 1278, 459)),
    ('roles', 18, 'step=3; principles()', (64, 132, 1472, 573)),
    ('overview', 5, 'overview(false)', (51, 82, 1498, 709)),
    ('original', 5, 'sources()', (72, 87, 1456, 595)),
    ('paths', 5, 'classify()', (44, 175, 1512, 541)),
    ('versions', 17, 'revisions()', (42, 186, 1516, 538)),
    ('search', 23, 'search()', (38, 152, 1524, 632)),
    ('week', 10, "calendar(260,235,'7일')", (0, 0, 520, 410)),
    ('proposal', 17, 'proposal()', (72, 180, 1456, 522)),
    ('check', 11, 'verify()', (85, 187, 1470, 519)),
    ('decision', 5, 'approvals()', (51, 158, 1498, 620)),
    ('reuse', 22, 'workbench(true)', (216, 229, 1168, 475)),
]

if os.environ.get('CODEX_SANDBOX') == 'seatbelt':
    raise SystemExit('Canvas export requires a normal macOS execution environment.')
options = {}
if sys.platform == 'darwin':
    options = {'executable_path': str(Path.home() / '.local/bin/codex-chart-edge'), 'args': ['--disable-gpu']}
DEST.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(**options)
    try:
        page = browser.new_page(offline=True)
        page.goto((ROOT / 'motion/knowledge-guide.html').as_uri() + '#export')
        page.evaluate("""async () => {
            await document.fonts.ready;
            document.body.replaceChildren(canvas);
            canvas.style.width = 'auto';
        }""")
        for name, moment, draw, bounds in art:
            x, y, w, h = bounds
            scale = 2 if w < 800 else 1.5
            size = {'width': round(w * scale), 'height': round(h * scale)}
            page.set_viewport_size(size)
            page.evaluate("""([x,y,k,t]) => {
                canvas.width=innerWidth; canvas.height=innerHeight;
                ctx.fillStyle='#f4f0e7'; ctx.fillRect(0,0,innerWidth,innerHeight);
                ctx.scale(k,k); ctx.translate(-x,-y);
                ctx.lineCap='round'; ctx.lineJoin='round';
                clock=local=t; step=Math.floor(t/6); phase=t%6;
            }""", [x, y, scale, moment])
            page.evaluate('() => {' + draw + '}')
            page.screenshot(path=DEST / (name + '.png'))
            print(name, size)
    finally:
        browser.close()
