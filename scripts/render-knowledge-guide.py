"""Capture the offline guide with WebCodecs and add chapter markers."""
import base64
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / 'motion/knowledge-guide.html'
DEST = ROOT / 'dist/knowledge-guide.mp4'
FPS = 30

# Encode the current canvas directly in Edge. No per-frame PNG files.
INIT = """async () => {
    const config = {
        codec:'avc1.640028', width:canvas.width, height:canvas.height,
        bitrate:5100000, framerate:30, latencyMode:'realtime',
        avc:{format:'annexb'}
    };
    if (!(await VideoEncoder.isConfigSupported(config)).supported)
        throw Error('H.264 canvas encoding unavailable');
    window.encoded=[];
    window.encoder=new VideoEncoder({
        output(chunk){
            const data=new Uint8Array(chunk.byteLength);
            chunk.copyTo(data);
            encoded.push(data);
        },
        error(err){window.codecError=String(err)}
    });
    encoder.configure(config);
    window.readBlob=blob=>new Promise((resolve,reject)=>{
        const reader=new FileReader();
        reader.onload=()=>resolve(reader.result.split(',')[1]);
        reader.onerror=reject;
        reader.readAsDataURL(blob);
    });
    return [seconds,chapters.map(c=>c[0]),await readBlob(audioBlob)];
}"""

CHUNK = """async ([start,end]) => {
    for(let i=start;i<end;i++){
        draw(i/30);
        const frame=new VideoFrame(canvas,{timestamp:Math.round(i*1000000/30)});
        encoder.encode(frame,{keyFrame:i%60===0});
        frame.close();
        if(encoder.encodeQueueSize>6) await encoder.flush();
        if(window.codecError)throw Error(codecError);
    }
    await encoder.flush();
    if(encoded.length!==end-start)throw Error('Encoded frame count mismatch');
    return readBlob(new Blob(encoded.splice(0)));
}"""


def render(page, folder):
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.goto(HTML.as_uri())
    seconds, titles, audio = page.evaluate(INIT)
    frames = FPS * seconds
    wav = folder / 'guide.wav'
    wav.write_bytes(base64.b64decode(audio))
    chapters = folder / 'chapters.txt'
    meta = [';FFMETADATA1', 'title=개인 지식 베이스는 어떻게 작동할까?']
    for i, name in enumerate(titles):
        meta.extend(['[CHAPTER]', 'TIMEBASE=1/1', f'START={i*18}', f'END={(i+1)*18}', f'title={name}'])
    chapters.write_text('\n'.join(meta)+'\n')
    track = folder / 'guide.h264'
    with track.open('wb') as stream:
        for first in range(0, frames, 90):
            last = min(first + 90, frames)
            data = page.evaluate(CHUNK, [first, last])
            if errors:
                raise RuntimeError(errors)
            stream.write(base64.b64decode(data))
            if last % 540 == 0:
                print(f'{last}/{frames}', flush=True)
    page.evaluate('encoder.close()')
    result = folder / DEST.name
    subprocess.run(['ffmpeg', '-v', 'error', '-r', str(FPS), '-i', str(track), '-i', str(wav),
                    '-i', str(chapters), '-map', '0:v', '-map', '1:a', '-map_chapters', '2',
                    '-map_metadata', '2', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
                    '-movflags', '+faststart', str(result)], check=True)
    probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                                               '-show_chapters','-of','json',str(result)]))
    video, sound = probe['streams'][:2]
    if (video['width'],video['height'],int(video['nb_frames']),video['avg_frame_rate'],
        video['codec_name'],sound['codec_name']) != (1920,1080,frames,'30/1','h264','aac'):
        raise ValueError('Unexpected video format')
    if any(abs(float(s['duration'])-seconds)>1/FPS for s in (video,sound)):
        raise ValueError('Duration mismatch')
    if [ch['tags']['title'] for ch in probe['chapters']] != titles:
        raise ValueError('Chapter mismatch')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(result),'-f','null','-'],check=True)
    result.replace(DEST)
    print(DEST)


if __name__ == '__main__':
    if os.environ.get('CODEX_SANDBOX') == 'seatbelt':
        raise SystemExit('Browser export requires a normal macOS execution environment.')
    options = {}
    if sys.platform == 'darwin':
        options = {'executable_path': str(Path.home()/'.local/bin/codex-chart-edge'),
                   'args': ['--disable-gpu']}
    DEST.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=DEST.parent) as temp, sync_playwright() as p:
        browser = p.chromium.launch(**options)
        try:
            render(browser.new_page(offline=True, viewport={'width':1920,'height':1080}),Path(temp))
        finally:
            browser.close()
