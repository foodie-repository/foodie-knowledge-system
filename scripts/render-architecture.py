"""Export the architecture pilot from its web timeline and synthesized score."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'motion/architecture.html'
TARGET = ROOT / 'dist/architecture-pilot.mp4'
FPS = 30


def export(page, dest):
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(SOURCE.as_uri())
    page.wait_for_function('player.readyState >= 2')
    duration = page.evaluate('player.duration')
    if duration != page.evaluate('seconds'):
        raise ValueError('Audio duration differs from the animation')
    frames = round(duration * FPS)
    wav = dest.with_suffix('.wav')
    audio = page.evaluate("""async () => {
        const blob = await (await fetch(player.src)).blob();
        const reader = new FileReader();
        const result = new Promise(resolve => reader.onload = () => resolve(reader.result));
        reader.readAsDataURL(blob);
        return (await result).split(',')[1];
    }""")
    wav.write_bytes(base64.b64decode(audio))
    command = [
        'ffmpeg', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'png',
        '-i', 'pipe:0', '-i', str(wav), '-map', '0:v:0', '-map', '1:a:0',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:v', 'libx264', '-crf', '16', '-threads', '6', '-preset', 'fast',
        '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart',
        '-metadata', 'title=개인 지식 베이스의 구조 · Foodie Knowledge System', str(dest)
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for frame in range(frames):
            png = page.evaluate("""time => {
                draw(time);
                return canvas.toDataURL('image/png').split(',')[1];
            }""", frame / FPS)
            if errors:
                raise RuntimeError(errors)
            encoder.stdin.write(base64.b64decode(png))
            if frame % 90 == 0:
                print(f'{frame}/{frames}', flush=True)
    if encoder.returncode:
        raise RuntimeError('MP4 encoding failed')
    video, sound = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(dest)
    ]))['streams']
    if (video['codec_name'], video['width'], video['height'], video['avg_frame_rate'],
            int(video['nb_frames']), sound['codec_name']) != ('h264', 1920, 1080, f'{FPS}/1', frames, 'aac'):
        raise ValueError('Unexpected MP4 format')
    if any(abs(float(s['duration']) - duration) > 1 / FPS for s in (video, sound)):
        raise ValueError('MP4 length mismatch')
    subprocess.run(['ffmpeg', '-xerror', '-v', 'error', '-i', str(dest), '-f', 'null', '-'], check=True)


if __name__ == '__main__':
    if os.environ.get('CODEX_SANDBOX') == 'seatbelt':
        raise SystemExit('Browser export requires a normal macOS execution environment.')
    options = {}
    if sys.platform == 'darwin':
        options = {'executable_path': str(Path.home()/'.local/bin/codex-chart-edge'),
                   'args': ['--disable-gpu']}
    TARGET.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TARGET.parent) as temp, sync_playwright() as p:
        target = Path(temp) / TARGET.name
        browser = p.chromium.launch(**options)
        try:
            export(browser.new_page(viewport={'width': 1920, 'height': 1080}, offline=True), target)
        finally:
            browser.close()
        target.replace(TARGET)
        print(TARGET)
