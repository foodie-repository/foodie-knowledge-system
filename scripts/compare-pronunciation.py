"""Compare the dry guide narration with F5 pronunciation and pause variants."""
import ast
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf
from supertonic import TTS

root = Path(__file__).resolve().parents[1]
work = root / 'output/guide'
dest = root / 'dist/voice-samples'
page = (root / 'motion/knowledge-guide.html').read_text()
chapters = ast.literal_eval(page.split('const chapters=', 1)[1].split('];', 1)[0] + ']')
timing = json.loads(page.split('const durations=', 1)[1].split(';', 1)[0])
rules = json.loads((root / 'motion/pronunciation-ko.json').read_text())
# Chapter, cue (zero based), quiet point in the untrimmed synthesis, extra pause.
cases = [(3, 1, 3.19, .22), (2, 1, 2.85, .18), (4, 0, 1.98, .24)]
rate = 44100


def corrected(caption):
    for group in rules.values():
        for written, spoken in group.items():
            caption = caption.replace(written, spoken)
    return caption


def synthesize(folder):
    with TemporaryDirectory(dir=folder) as tmp:
        tts = TTS(model_dir=Path(tmp) / 'model', auto_download=True, intra_op_num_threads=4)
        voice = tts.get_voice_style(voice_name='F5')
        for n, (i, j, _, _) in enumerate(cases, 1):
            np.random.seed(190 + i * 10 + j)
            data, _ = tts.synthesize(corrected(chapters[i][j+2]), voice_style=voice,
                                     lang='ko', speed=1.04, total_steps=18)
            sf.write(folder / f'{n}-B.wav', data.flatten(), tts.sample_rate, subtype='FLOAT')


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
    original, sr = sf.read(work / 'speech.wav', dtype='float32')
    if sr != rate or original.shape != (sum(map(sum, timing)) * rate,):
        raise ValueError('Check the dry narration and guide timing')
    dest.mkdir(parents=True, exist_ok=True)
    playlist = []
    gap = np.zeros(round(.55 * rate), dtype='float32')
    for n, (i, j, point, pause) in enumerate(cases, 1):
        offset = sum(map(sum, timing[:i])) + sum(timing[i][:j])
        a, _ = level(original[offset * rate:(offset + timing[i][j]) * rate])
        raw, sr = sf.read(folder / f'{n}-B.wav', dtype='float32')
        if sr != rate or np.max(np.abs(raw[round((point-.02)*rate):round((point+.02)*rate)])) > .008:
            raise ValueError(f'Recheck the pause in sample {n}')
        b, start = level(raw)
        pos = round(point * rate) - start
        c = np.insert(b, pos, np.zeros(round(pause * rate)))
        fade = np.linspace(1, 0, round(.005 * rate))
        c[pos-len(fade):pos] *= fade
        end = pos + round(pause * rate)
        c[end:end+len(fade)] *= fade[::-1]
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
