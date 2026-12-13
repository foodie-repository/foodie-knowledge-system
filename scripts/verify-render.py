"""Check local files and a simulated Pages project path without a web server."""
import os
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / 'output/playwright'
BASE = 'https://preview.invalid/foodie-knowledge-system/'


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def check_images(page, expected):
    images = page.evaluate("""async () => {
        const images = Array.from(document.images);
        for (const img of images) {
            img.loading = 'eager';
            await img.decode();
        }
        return images.map(img => img.complete && img.naturalWidth > 0 && img.naturalHeight > 0);
    }""")
    require(len(images) == expected and all(images), f'{page.url}: invalid images {images}')


def check_page(page, root):
    require(page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),
            f'Horizontal overflow: {page.url}')
    require('**' not in page.inner_text('main'), 'Unrendered Markdown')
    for target in page.locator('a[href]').evaluate_all("els => els.map(el => el.getAttribute('href'))"):
        if target.startswith('#'):
            require(page.locator(target).count(), f'Broken anchor {target}')
        else:
            require((root / urlsplit(target).path).is_file(), f'Broken link {target}')


def check_walkthrough(page, mobile):
    for key, packets in [('pipeline', [0, 2, 1, 2, 2]), ('curator', [0, 1, 1, 2, 3, 2])]:
        page.click(f'#tab-{key}')
        require(page.get_attribute('#walkthrough-panel', 'aria-labelledby') == f'tab-{key}',
                f'Panel label does not match the selected tab: {key}')
        stage = page.locator(f'#svg-stage-{key}')
        require(stage.is_visible() and page.locator('.svg-stage:visible').count() == 1, key)
        page.click('#btn-next')
        page.keyboard.press('ArrowRight')
        require(page.inner_text('#step-counter').startswith('장면 3 /'), 'ArrowRight after button click')
        page.keyboard.press('ArrowLeft')
        require(page.inner_text('#step-counter').startswith('장면 2 /'), 'ArrowLeft')
        for index, expected in enumerate(packets):
            page.locator('.step-pill').nth(index).click()
            page.wait_for_timeout(480)
            label = f'{key} {index+1}/{len(packets)}'
            require(page.inner_text('#step-counter') == f'장면 {index+1} / {len(packets)}', label)
            require(stage.locator('.pele-node.is-active').count() > 0, f'No highlighted node: {label}')
            require(stage.locator('.flow-packet').count() == expected, f'Wrong animation: {label}')
            require(stage.evaluate("""s => {
                const box = s.getBoundingClientRect();
                return [...s.querySelectorAll('.pele-node.is-active')].some(el => {
                    const r = el.getBoundingClientRect();
                    return r.left >= box.left && r.right <= box.right;
                });
            }"""), f'No visible focus: {label}')
            if index == 2 and not mobile:
                dot = stage.locator('.flow-packet').first
                before = dot.get_attribute('cx')
                page.wait_for_timeout(100)
                require(before != dot.get_attribute('cx'), 'Stationary motion: ' + label)
            if (key, index) in [('pipeline', 2), ('curator', 4)]:
                page.screenshot(path=SHOTS / f'{key}-{page.viewport_size["width"]}.png', full_page=True)
        require(page.is_disabled('#btn-next'), 'Last step')
        page.click('#btn-reset')
        require(stage.locator('.flow-packet,.is-dim').count() == 0, 'Reset')
        require(stage.evaluate('s => s.scrollWidth <= s.clientWidth + 1'), 'Overview must fit')
    if not mobile:
        page.click('#btn-play')
        page.wait_for_function("document.querySelector('#step-counter').textContent === '장면 2 / 6'", timeout=9500)
        page.click('#btn-play')
        require(page.inner_text('#btn-play') == '자동 재생', 'Pause')
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_function("!document.querySelector('.flow-packet')")
        page.click('#btn-next')
        require(stage.locator('.flow-packet').count() == 0, 'Motion reduction')


def check_guide(page, width):
    links = page.locator('.chapter-links')
    require(links.count() == 16, 'Expected 16 chapter links')
    labels = links.all_inner_texts()
    for i in range(16):
        pair = links.nth(i).locator('a')
        require(pair.first.get_attribute('href') == f'guide.html#chapter-{i+1:02}', 'Film link')
        require(pair.last.get_attribute('href') == f'slides.html#{2 if i == 0 else i+3}', 'Slide link')
    links.nth(8).locator('a').first.click()
    page.wait_for_url('**/guide.html#chapter-09')
    page.wait_for_function("player.readyState >= 2 && !player.seeking && player.currentTime === starts[8]")
    require(page.evaluate("player.src.startsWith('data:audio/mp4') && player.paused"), 'Missing narration')
    require(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), 'Film overflow')
    times = page.evaluate("starts.map(t => stamp(t).padStart(5, '0'))")
    require(len(times) == 17, 'Unexpected chapter count')
    for i, label in enumerate(labels):
        require(f'{times[i]}–{times[i+1]}' in label, f'Chapter timing mismatch {i+1}: {label}')
        page.evaluate("id => location.hash = id", f'chapter-{i+1:02}')
        page.wait_for_function("i => !player.seeking && player.currentTime === starts[i]", arg=i)
    page.click('#play')
    page.wait_for_function('player.currentTime > starts[15]+.3')
    page.click('#play')
    require(page.evaluate('player.paused'), 'Pause film')
    print(f'guide {width} OK, 16 chapter times, links, seeking and narration')
    return times


def check_motion(page, width):
    page.wait_for_function("typeof film !== 'undefined' && voice.readyState >= 2")
    require(page.evaluate('voice.paused && Math.abs(voice.duration-film.frames/30) <= 1/30'),
            'Voice and animation must share one clock')
    require(page.locator('#notes button').count() == 9, 'Chapter transcript')
    require(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), 'Movie overflow')
    page.screenshot(path=SHOTS / f'motion-{width}.png', full_page=True)
    page.click('#play')
    page.wait_for_function('voice.currentTime > 1.2 && Number(track.value) > 1')
    page.click('#play')
    require(page.evaluate('voice.paused && !voice.muted'), 'Audio pause')
    page.click('#mute')
    require(page.evaluate('voice.muted'), 'Mute')
    page.click('#mute')
    for i in [8, 1, 4, 2, 6, 0, 5, 7, 3]:
        page.select_option('#chapter', index=i)
        page.wait_for_function("i=>!voice.seeking && chapter.selectedIndex===i && "
                               "Math.abs(voice.currentTime-film.chapters[i].at-.45)<.05", arg=i)
    page.click('#cc')
    require(page.get_attribute('#cc', 'aria-pressed') == 'false', 'Captions off')
    page.click('#cc')
    page.click('summary')
    page.locator('#notes button').last.click()
    require(page.evaluate('chapter.selectedIndex === 8 && captions'), 'Transcript seek')
    page.evaluate('seek(end-.65)')
    page.click('#play')
    page.wait_for_function('voice.ended')
    page.click('#play')
    page.wait_for_function('!voice.paused && voice.currentTime < 2 && chapter.selectedIndex === 0')
    page.click('#play')
    print(f'motion {width} OK, sound controls, captions, seeking, end and replay')


def verify(browser, mobile):
    errors = []
    width = 390 if mobile else 1440
    root = ROOT / ('output/pages' if mobile else 'dist')
    base = BASE if mobile else root.as_uri() + '/'
    context = browser.new_context(viewport={'width': width, 'height': 844 if mobile else 900},
                                  color_scheme='light', reduced_motion='no-preference')
    if mobile:
        def local_file(route):
            url = route.request.url
            path = (root / unquote(urlsplit(url[len(BASE):]).path)).resolve()
            if url.startswith(BASE) and root in path.parents and path.is_file():
                route.fulfill(path=path)
            else:
                errors.append('Out of scope: ' + url)
                route.abort()
        context.route('**/*', local_file)
    page = context.new_page()
    page.set_default_timeout(6000)
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
    page.on('requestfailed', lambda req: errors.append(req.url))
    page.on('response', lambda res: errors.append(res.url) if res.status >= 400 else None)
    try:
        for stem in ['index', 'architecture', 'interactive']:
            page.goto(base + stem + '.html')
            if stem != 'interactive':
                check_images(page, 7 if stem == 'index' else 13)
                require(page.locator('img[src^="diagrams/svg/"]').count() == 6, 'Missing diagram')
            if stem == 'index':
                require(page.locator('a[download]').count() == int(not mobile), 'PDF link mismatch')
            check_page(page, root)
            for scheme in ['light', 'dark']:
                if scheme == 'dark':
                    page.click('#theme-toggle')
                page.wait_for_timeout(200)
                bg = page.evaluate('getComputedStyle(document.documentElement).backgroundColor')
                require(bg == {'light': 'rgb(244, 240, 231)', 'dark': 'rgb(11, 17, 32)'}[scheme],
                        'Wrong theme: ' + scheme + ' ' + bg)
                if stem != 'interactive':
                    page.screenshot(path=SHOTS / f'{stem}-{width}-{scheme}.png')
            if stem == 'interactive':
                if not mobile:
                    page.click('#theme-toggle')
                check_walkthrough(page, mobile)
            else:
                page.click('#theme-toggle')
            check_page(page, root)
            print(f'{stem} {width} OK')
        page.goto(base + 'architecture.html')
        times = check_guide(page, width)
        page.goto(base + 'motion.html')
        check_motion(page, width)
        page.goto(base + 'slides.html')
        check_images(page, 17)
        require(page.locator('section').count() == 18, 'Expected 18 slides')
        labels = page.locator('section .meta').all_text_contents()
        require(len(labels) == 18, 'Missing slide labels')
        for i, label in enumerate(labels[1:]):
            require(times[max(0, i-1)] in label, 'Slide timing mismatch: ' + label)
        if not mobile:
            for i in range(1, 19):
                page.goto(base + f'slides.html#{i}')
                page.wait_for_timeout(220)
                slide = page.locator(f'section[id="{i}"]')
                require(slide.evaluate("""s => s.scrollHeight <= s.clientHeight + 1 &&
                    s.scrollWidth <= s.clientWidth + 1 &&
                    s.getBoundingClientRect().left >= -1 && s.getBoundingClientRect().right <= innerWidth+1"""),
                        f'Clipped slide {i}')
                page.screenshot(path=SHOTS / f'slide-{i:02}.png')
            page.set_viewport_size({'width': 1280, 'height': 720})
            page.mouse.move(640, 580)
            page.wait_for_timeout(350)
            require(page.evaluate("""() => {
                const note = document.querySelector('section[id="18"] .point');
                const controls = document.querySelector('.bespoke-marp-osc');
                return note.getBoundingClientRect().bottom <= controls.getBoundingClientRect().top;
            }"""), 'Marp controls cover the takeaway')
            page.screenshot(path=SHOTS / 'widescreen.png')
        require(not errors, str(errors))
        print(f'slides {width} OK, no console or request errors')
    finally:
        context.close()


if __name__ == '__main__':
    require(os.environ.get('CODEX_SANDBOX') != 'seatbelt', 'Run browser checks outside the macOS sandbox.')
    options = {}
    if sys.platform == 'darwin':
        options = {'executable_path': str(Path.home() / '.local/bin/codex-chart-edge'), 'args': ['--disable-gpu']}
    SHOTS.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**options)
        try:
            verify(browser, False)
            verify(browser, True)
        finally:
            browser.close()
