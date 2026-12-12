import {readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';

export function buildMotion(root, output) {
  const read = name => readFileSync(join(root, name), 'utf8');
  const story = JSON.parse(read('motion/script.json'));
  const timing = JSON.parse(read('motion/timing.json'));
  let frame = 0;
  if (story.length !== timing.length) throw new Error('Chapter count changed');
  for (const [i, [, ...lines]] of story.entries()) {
    if (lines.length !== timing[i].length) throw new Error('Missing narration at chapter '+(i+1));
    for (const [start, duration] of timing[i]) {
      if (start !== frame || duration<=0) throw new Error('Invalid cue at '+start);
      frame += duration;
    }
  }
  const html = read('motion/player.html')
    .replace('/*TIMELINE*/', () => read('node_modules/gsap/dist/gsap.min.js'))
    .replace('/*GRAPHICS*/', () => read('motion/film.js'))
    .replace('/*DATA*/', () => 'const story = '+JSON.stringify(story).replaceAll('<','\\u003c')+', timing = '+JSON.stringify(timing)+';')
    .replace('VOICE_DATA', () => readFileSync(join(root, 'motion/voice.m4a')).toString('base64'));
  writeFileSync(join(output,'motion.html'),html);
}
