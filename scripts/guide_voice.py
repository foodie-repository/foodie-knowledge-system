"""Speech-only readings and reviewed pauses for the F5 guide."""
import json
from pathlib import Path

import numpy as np

rules = json.loads((Path(__file__).resolve().parents[1] / 'motion/pronunciation-ko.json').read_text())
# Positions are measured in seconds on the untrimmed F5 takes.
pauses = {
    '한 대화 묶음을 세션이라고 합니다. 그 안의 메시지나 작업 하나가 이벤트입니다.': (2.85, .18),
    '출처와 세션 번호, 이벤트 번호가 같으면 폴더를 옮겨도 같은 기록으로 봅니다.': (1.98, .24),
}


def corrected(caption):
    for group in rules.values():
        for written, spoken in group.items():
            caption = caption.replace(written, spoken)
    return caption


def take(tts, voice, i, j, caption):
    # Preserve the reviewed takes from the twelve original chapters.
    np.random.seed(160 + i * 10 + j)
    spoken = caption.replace('AI', '에이아이').replace('지식베이스라고', '지식 베이스라고')
    data, _ = tts.synthesize(spoken, voice_style=voice, lang='ko', speed=1.04, total_steps=18)
    return data.flatten()


def add_pause(data, rate, point, pause):
    pos = round(point * rate)
    margin = round(.02 * rate)
    if not margin <= pos <= len(data)-margin or np.max(np.abs(data[pos-margin:pos+margin])) > .008:
        raise ValueError(f'Recheck the pause at {point} seconds')
    extra = round(pause * rate)
    result = np.insert(data, pos, np.zeros(extra))
    fade = np.linspace(1, 0, round(.005 * rate))
    result[pos-len(fade):pos] *= fade
    result[pos+extra:pos+extra+len(fade)] *= fade[::-1]
    return result


def prepare(data, rate):
    voiced = np.flatnonzero(np.abs(data) > 0.003)
    if not len(voiced):
        raise ValueError('Silent take')
    data = data[max(0, voiced[0]-rate//12):voiced[-1]+rate//6]
    fade = np.linspace(0, 1, rate//100)
    data[:len(fade)] *= fade
    data[-len(fade):] *= fade[::-1]
    data *= min(0.09 / np.sqrt(np.mean(data**2)), 0.94 / np.max(np.abs(data)))
    return data
