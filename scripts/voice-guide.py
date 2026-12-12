"""Synthesize each caption locally, then align the guide's animation to the speech."""
import ast
import math
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf
from supertonic import TTS

root = Path(__file__).resolve().parents[1]
work = root / 'output/guide'
work.mkdir(parents=True, exist_ok=True)
page = root / 'motion/knowledge-guide.html'
source = page.read_text()
chapters = ast.literal_eval(source.split('const chapters=', 1)[1].split('];', 1)[0] + ']')
cache = TemporaryDirectory(dir=work)
tts = TTS(model_dir=Path(cache.name) / 'model', auto_download=True, intra_op_num_threads=4)
voice = tts.get_voice_style(voice_name='F5')
rate = tts.sample_rate
timing, sounds = [], []
for i, (_, _, *lines) in enumerate(chapters):
    lengths = []
    for j, caption in enumerate(lines):
        np.random.seed(190 + i * 10 + j)
        spoken = caption.replace('AI', '에이아이').replace('지식베이스라고', '지식 베이스라고')
        data, _ = tts.synthesize(spoken, voice_style=voice, lang='ko', speed=1.04, total_steps=18)
        data = data.flatten()
        voiced = np.flatnonzero(np.abs(data) > 0.003)
        if not len(voiced):
            raise ValueError(caption)
        data = data[max(0, voiced[0]-rate//12):voiced[-1]+rate//6]
        fade = np.linspace(0, 1, rate//100)
        data[:len(fade)] *= fade
        data[-len(fade):] *= fade[::-1]
        data *= min(0.09 / np.sqrt(np.mean(data**2)), 0.94 / np.max(np.abs(data)))
        lead = 0.55 if j == 0 else 0.23
        length = max(6, math.ceil(lead + len(data)/rate + 0.43))
        if j == len(lines) - 1:
            length += (-(sum(lengths) + length)) % 3  # Resolve on a musical beat.
        lengths.append(length)
        pad = round(lead * rate)
        sounds.append(np.pad(data, (pad, length*rate-len(data)-pad)))
        print(f'{i+1}.{j+1}  {len(data)/rate:.2f}/{length}  {caption}', flush=True)
    timing.append(lengths)
cache.cleanup()
sf.write(work / 'speech.wav', np.concatenate(sounds), rate)
# The renderer mixes this track with the score after the timings have been updated.
current = page.read_text()
if current.split('const chapters=')[1].split('];')[0] != source.split('const chapters=')[1].split('];')[0]:
    raise ValueError('Captions changed during synthesis')
page.write_text(re.sub(r'const durations=.*?;', f'const durations={timing};', current))
print(timing)
