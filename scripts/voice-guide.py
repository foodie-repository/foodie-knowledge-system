"""Synthesize each caption locally, then align the guide's animation to the speech."""
import ast
import math
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf
from supertonic import TTS

from guide_voice import add_pause, corrected, pauses, prepare, take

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
        data = take(tts, voice, i, j, corrected(caption))
        if caption in pauses:
            data = add_pause(data, rate, *pauses[caption])
        data = prepare(data, rate)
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
