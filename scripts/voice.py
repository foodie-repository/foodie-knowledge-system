"""Optional local synthesis. Standard site builds only read the checked-in master."""
import json
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
import soundfile as sf
from supertonic import TTS

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'motion'
TEMP = ROOT / 'output/motion'
TEMP.mkdir(parents=True, exist_ok=True)
story = json.loads((SOURCE / 'script.json').read_text(encoding='utf-8'))
cache = TemporaryDirectory(dir=TEMP)
tts = TTS(model_dir=Path(cache.name) / 'model', auto_download=True, intra_op_num_threads=4)
voice = tts.get_voice_style(voice_name='F2')
rate = tts.sample_rate
sounds = []
fps = 30
cues = []
start = 0
pronunciation = {'AI': '에이아이', '28일': '이십팔 일', '5월': '오월', '6월': '유월', '30일': '삼십 일'}

for chapter, (_, *lines) in enumerate(story):
    times = []
    cues.append(times)
    for i, text in enumerate(lines):
        np.random.seed(chapter * 100 + i + 5)
        for word, spoken in pronunciation.items():
            text = text.replace(word, spoken)
        data, _ = tts.synthesize(text, voice_style=voice, lang='ko', speed=1.08, total_steps=14)
        data = data.flatten()
        voiced = np.flatnonzero(np.abs(data) > 0.003)
        if not len(voiced):
            raise ValueError(f'No voice at {chapter}, {i}')
        data = data[max(0, voiced[0]-rate//12):voiced[-1]+rate//7]
        fade = np.linspace(0, 1, rate//100)
        data[:len(fade)] *= fade
        data[-len(fade):] *= fade[::-1]
        data *= min(0.085 / np.sqrt(np.mean(data**2)), 0.91 / np.max(np.abs(data)))
        lead = 0.70 if not i else 0.12
        tail = 1.65 if chapter == len(story)-1 and i == len(lines)-1 else 0.43
        frames = round((lead + len(data)/rate + tail)*fps)
        times.append([start, frames])
        pad = round(lead * rate)
        length = round((start+frames)*rate/fps) - round(start*rate/fps)
        sounds.append(np.pad(data, (pad, length - len(data) - pad)))
        print(f'{start/fps:6.2f}  {frames/fps:4.1f}  {text}', flush=True)
        start += frames

sf.write(TEMP / 'voice.wav', np.concatenate(sounds), rate)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(TEMP / 'voice.wav'),
                '-af', 'highpass=f=65,loudnorm=I=-17:TP=-2:LRA=8', '-ar', '48000',
                '-t', str(start / fps), '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(TEMP / 'voice.m4a')], check=True)
(TEMP / 'voice.m4a').replace(SOURCE / 'voice.m4a')
(SOURCE / 'timing.json').write_text('[\n  ' + ',\n  '.join(map(json.dumps, cues)) + '\n]\n', encoding='utf-8')
cache.cleanup()
print(f'{start} frames · {start / fps:.2f} s')
