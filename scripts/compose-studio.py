"""Composite the studio titles, then mux the pilot audio unchanged."""
import argparse
from zipfile import ZipFile
import ast
import math
import subprocess
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'output/studio'
DIST = ROOT / 'dist'
PILOT = DIST / 'architecture-pilot.mp4'
FPS = 30
W, H = 1920, 1080
source = (ROOT / 'motion/architecture.html').read_text()
captions = ast.literal_eval(source.split('const captions=', 1)[1].split(';', 1)[0])
locations = [
    (-5.8, 1.35, '사람과 AI', .12), (0, 2.72, '지식 허브', .43),
    (5.3, 2.72, '프로젝트 원본', .72), (-3.56, -2.77, '로컬 세션 기록', 1.02),
    (.1, -2.77, '큐레이터', 1.28), (3.01, -.51, '사람의 검토', 1.52),
    (6, -2.77, '전역 지침·스킬', 1.8)
]
jade = '#85ffed'
lavender = '#dcd7ff'
amber = '#ffca91'


@lru_cache(maxsize=32)
def font(size, weight):
    return ImageFont.truetype(str(Path.home() / 'Library/Fonts' / f'Pretendard-{weight}.ttf'), size)


def ease(t, start, duration):
    x = min(1, max(0, (t - start) / duration))
    return x**3 * (10 + x * (6*x - 15))


def composite(frame):
    t = frame / FPS
    src = WORK / f'studio-{frame+1:04}.png'
    frame_data = cv2.imread(str(src))
    if frame_data is None:
        raise FileNotFoundError(f'Blender frame missing or incomplete: {src}')
    rgb = cv2.cvtColor(frame_data, cv2.COLOR_BGR2RGB)
    if rgb.shape != (H, W, 3):
        raise ValueError(f'Expected Full HD frame at {src}')
    # Diffuse only the brightest highlights. Titles stay sharp.
    small = cv2.resize(rgb, (480, 270), interpolation=cv2.INTER_AREA)
    bloom = cv2.GaussianBlur(cv2.subtract(small, (142, 142, 142, 0)), (0, 0), 4)
    rgb = cv2.addWeighted(rgb, 1., cv2.resize(bloom, (W, H)), .62, 0.)
    zoom = ease(t, 5.64, 1.65) - ease(t, 14.23, 1.64)
    detail = ease(zoom, .82, .18)
    if detail:
        shade = np.clip((np.arange(W)-955)/330, 0, 1) * detail * .86
        rgb[:, 955:] = (rgb[:, 955:] * (1-shade[955:,None]) + shade[955:,None] * [8,15,37]).astype(np.uint8)
    img = Image.fromarray(rgb)
    draw = ImageDraw.Draw(img, 'RGBA')

    def label(s, x, y, size, color='#ffffff', alpha=1., anchor='mm', weight='Bold'):
        if alpha <= .005:
            return
        face = font(size, weight)
        opacity = round(255 * alpha)
        xy = round(x), round(y)
        draw.text((xy[0], xy[1]+2), s, font=face, anchor=anchor, fill=(4,8,26,opacity//2),
                  stroke_width=3, stroke_fill=(4,8,26,opacity//4))
        draw.text(xy, s, font=face, anchor=anchor, fill=color+f'{opacity:02x}')

    yaw = (-.045*(1-ease(t,0,4)) + .023*ease(t,14,4)
           + zoom*(.165-.31*ease(t,7,7)))
    elevation = .693+.115*(1-ease(t,0,3))-.14*zoom
    scale = W/(16-5.42*zoom)
    overview = 1-ease(zoom,0,.24)
    for i,(x,y,name,start) in enumerate(locations):
        x += 2.95*zoom
        y += .82*zoom
        px = 960 + scale * (x*math.cos(yaw)+y*math.sin(yaw))
        py = 540 + scale * ((x*math.sin(yaw)-y*math.cos(yaw))*math.sin(elevation)
                            + (.08+.13*zoom)*math.cos(elevation))
        opacity = ease(t,start+.53,.38) * (1 if i in (0,3) else overview)
        label(name, px, min(913, py+111+28*zoom), 36, jade if i in (0,3) and zoom>.6 else '#ffffff', opacity)

    idx = max(i for i,(a,_,_) in enumerate(captions) if t >= a)
    start, section, subtitle = captions[idx]
    label('FOODIE   /   KNOWLEDGE SYSTEM', 78, 55, 23, jade, overview, 'lm')
    label('개인 지식 베이스의 구조', 76, 115, 54, '#ffffff', overview, 'lm')
    label(section, 1836, 72, 30, lavender, overview, 'rm')
    edge = overview*ease(t,2.85,.65)
    for s,x,y,c in [('안내 조회',650,285,lavender),('원본 위치 참조',1275,285,lavender),
                    ('대화 수집',639,571,jade),('승인 후 반영',1262,393,amber),
                    ('도구에 동기화',273,872,lavender)]:
        label(s,x,y,27,c,edge)
    change = ease(t,9.65,.58)
    first, second = detail*(1-change), detail*change
    label('대화가 생기는 곳',1210,280,50,'#ffffff',first,'lm')
    for i,tool in enumerate(['Codex','Claude Code','Antigravity','OmO']):
        k = ease(t,6.61+i*.28,.46)
        y = 404+i*104+18*(1-k)
        label(f'0{i+1}',1210,y,25,jade,first*k,'lm')
        label(tool,1290,y,40,lavender,first*k,'lm')
    label('대화는 어디에 남을까?',1170,280,48,'#ffffff',second,'lm')
    for i,(title,desc) in enumerate([('대화 수집','원본을 읽기 전용으로 엽니다.'),
                                     ('프로젝트 분류','작업 경로를 기준으로 나눕니다.'),
                                     ('로컬 저장','이전 버전도 함께 보관합니다.')]):
        k = ease(t,9.8+i*1.12,.58)
        y = 400+i*138+20*(1-k)
        label(f'0{i+1}',1170,y,25,jade,second*k,'lm')
        label(title,1235,y,38,jade,second*k,'lm')
        label(desc,1235,y+54,32,lavender,second*k,'lm','Medium')

    draw.rectangle((0,955,W,H),fill=(6,11,30,240))
    fade = ease(t,start,.32) if idx else 1
    if idx+1 < len(captions):
        fade *= 1-ease(t,captions[idx+1][0]-.24,.24)
    label(subtitle,960,1015+15*(1-fade),41,'#ffffff',fade)
    draw.rectangle((0,1073,W*t/18,1080),fill=jade)
    return img


def video():
    with TemporaryDirectory(dir=WORK) as tmp:
        dest = Path(tmp) / 'architecture-studio.mp4'
        opts = ['-c:v','libx264','-threads','8','-preset','fast','-crf','16','-pix_fmt','yuv420p',
                '-c:a','copy','-movflags','+faststart','-colorspace','bt709','-color_primaries','bt709',
                '-color_trc','bt709']
        cmd = ['ffmpeg','-v','error','-f','rawvideo','-s','1920x1080','-pix_fmt','rgb24',
               '-r',str(FPS),'-i','pipe:0','-i',str(PILOT),'-map','0:v','-map','1:a',
               '-vf','scale=out_color_matrix=bt709:out_range=tv',*opts,str(dest)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for frame in range(540):
                proc.stdin.write(composite(frame).tobytes())
        if proc.returncode:
            raise RuntimeError('Studio encode failed')
        pair = Path(tmp) / 'architecture-compare.mp4'
        subprocess.run(['ffmpeg','-v','error','-i',str(PILOT),'-i',str(dest),
                        '-filter_complex','[0:v][1:v]hstack=inputs=2[v]',
                        '-map','[v]','-map','0:a',*opts,str(pair)],check=True)
        for path in (dest, pair):
            path.replace(DIST/path.name)
    package()


def package():
    web = DIST / 'architecture-compare.html'
    web.write_bytes((ROOT / 'motion/compare-studio.html').read_bytes())
    with ZipFile(web.with_suffix('.zip'), 'w') as archive:
        for path in (web, web.with_suffix('.mp4')):
            archive.write(path, path.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', nargs='+', type=int)
    parser.add_argument('--package-only', action='store_true')
    args = parser.parse_args()
    if args.package_only:
        package()
    elif args.check:
        for n in args.check:
            composite(n).resize((960,540),Image.Resampling.LANCZOS).save(WORK/f'check-{n}.png')
    else:
        video()
