"""Compare the dry guide narration with F5 pronunciation and pause variants."""
import ast
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf
from supertonic import TTS

from guide_voice import add_pause, corrected, pauses, prepare, take

root = Path(__file__).resolve().parents[1]
work = root / 'output/guide'
dest = root / 'dist/voice-samples'
page = (root / 'motion/knowledge-guide.html').read_text()
chapters = ast.literal_eval(page.split('const chapters=', 1)[1].split('];', 1)[0] + ']')
timing = json.loads(page.split('const durations=', 1)[1].split(';', 1)[0])
# Keep the comparison order independent of the chapter order.
cases = [(3, 1), (2, 1), (4, 0)]
rate = 44100


def synthesize(folder):
    with TemporaryDirectory(dir=folder) as tmp:
        tts = TTS(model_dir=Path(tmp) / 'model', auto_download=True, intra_op_num_threads=4)
        voice = tts.get_voice_style(voice_name='F5')
        if tts.sample_rate != rate:
            raise ValueError('Check F5 sample rate and pause positions')
        for n, (i, j) in enumerate(cases, 1):
            caption = chapters[i][j+2]
            original = prepare(take(tts, voice, i, j, caption), rate)
            # Recreate the original dry PCM even after the guide uses B or C.
            sf.write(folder / f'{n}-A.wav', np.pad(original, round(.2 * rate)), rate, subtype='PCM_16')
            data = take(tts, voice, i, j, corrected(caption))
            sf.write(folder / f'{n}-B.wav', data, rate, subtype='FLOAT')


def level(data):
    # Apply a single gain per take so dynamics and pacing stay intact.
    voiced = np.flatnonzero(np.abs(data) > .003)
    start = max(0, voiced[0] - round(.12 * rate))
    clip = data[start:voiced[-1] + round(.18 * rate)].copy()
    meter = subprocess.run(
        ['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(rate), '-ac', '1', '-i', '-',
         '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
        input=clip.tobytes(), stderr=subprocess.PIPE, check=True)
    log = meter.stderr.decode()
    stats, _ = json.JSONDecoder().raw_decode(log[log.rindex('{'):])
    gain = min(-19 - float(stats['input_i']), -1.5 - float(stats['input_tp']))
    return clip * 10 ** (gain / 20), start


def save(name, data):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(rate),
                    '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '160k',
                    str(dest / f'{name}.mp3')], input=data.astype('<f4').tobytes(), check=True)


def export(folder):
    dest.mkdir(parents=True, exist_ok=True)
    playlist = []
    gap = np.zeros(round(.55 * rate), dtype='float32')
    for n, (i, j) in enumerate(cases, 1):
        offset = sum(map(sum, timing[:i])) + sum(timing[i][:j])
        caption = chapters[i][j+2]
        point, pause = (3.19, .22) if (i, j) == (3, 1) else pauses[caption]
        original, _ = sf.read(folder / f'{n}-A.wav', dtype='float32')
        raw, _ = sf.read(folder / f'{n}-B.wav', dtype='float32')
        a, _ = level(original)
        b, start = level(raw)
        c = add_pause(b, rate, point - start/rate, pause)
        for label, sound in zip('ABC', (a, b, c)):
            save(f'{n:02}-{label}', sound)
        trio = np.concatenate([a, gap, b, gap, c])
        save(f'{n:02}-ABC', trio)
        if playlist:
            playlist.extend([gap, gap])
        print(n, offset, round(sum(map(len, playlist))/rate, 2), corrected(chapters[i][j+2]))
        playlist.append(trio)
    save('all-ABC', np.concatenate(playlist))


if __name__ == '__main__':
    folder = work / 'listening'
    folder.mkdir(parents=True, exist_ok=True)
    synthesize(folder)
    export(folder)
