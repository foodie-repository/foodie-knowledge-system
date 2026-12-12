"""Render the same canvas as the web player, including subtitles and narration."""
import base64
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'dist'
TARGET = DEST / 'knowledge-system.mp4'


def encode(page, target):
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.goto((DEST / 'motion.html').as_uri())
    page.wait_for_function("voice.readyState >= 2")
    count, duration = page.evaluate('[film.frames,voice.duration]')
    if abs(count/30-duration) > 1/30:
        raise RuntimeError('Length mismatch between animation and voice')
    audio = ROOT / 'motion/voice.m4a'
    if base64.b64decode(page.evaluate("voice.src.split(',')[1]")) != audio.read_bytes():
        raise RuntimeError('Site build contains an older audio file')
    cmd = ['ffmpeg', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png',
           '-i', 'pipe:0', '-i', str(audio), '-map', '0:v:0', '-map', '1:a:0',
           '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-c:v', 'libx264', '-threads', '6', '-crf', '16', '-preset', 'fast',
           '-c:a', 'copy', '-metadata:s:a:0', 'language=kor',
           '-metadata', 'title=왜 28일이었을까? · Foodie Knowledge System',
           '-movflags', '+faststart', str(target)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for frame in range(count):
            png = page.evaluate("""i=>{
                film.draw(i,true);
                return canvas.toDataURL('image/png').split(',')[1];
            }""", frame)
            if errors:
                raise RuntimeError(errors)
            proc.stdin.write(base64.b64decode(png))
            if frame % 300 == 0:
                print(f'{frame}/{count}', flush=True)
    if proc.returncode:
        raise RuntimeError(f'FFmpeg exited with {proc.returncode}')
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-of', 'json',
                                               '-show_streams', str(target)]))
    video, track = probe['streams']
    if (video['codec_name'], video['width'], video['height'], video['avg_frame_rate'],
        int(video['nb_frames']), track['codec_name']) != ('h264',1920,1080,'30/1',count,'aac'):
        raise RuntimeError('Unexpected MP4 streams')
    if abs(float(video['duration'])-float(track['duration']))>1/30:
        raise RuntimeError('Output sync error')
    subprocess.run(['ffmpeg','-xerror','-v','error','-i',str(target),'-f','null','-'],check=True)
    print(f'{count} frames, {video["duration"]} s / audio {track["duration"]} s')


if __name__ == '__main__':
    if os.environ.get('CODEX_SANDBOX') == 'seatbelt':
        raise SystemExit('Browser export requires a normal macOS execution environment.')
    options = {}
    if sys.platform == 'darwin':
        options = {'executable_path': str(Path.home()/'.local/bin/codex-chart-edge'), 'args':['--disable-gpu']}
    (ROOT/'output').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT/'output') as temp, sync_playwright() as p:
        path = Path(temp) / TARGET.name
        browser = p.chromium.launch(**options)
        try:
            encode(browser.new_page(viewport={'width':1920,'height':1080}),path)
        finally:
            browser.close()
        path.replace(TARGET)
        print(TARGET)
