import { accessSync, constants, renameSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';

const target = 'dist/slides.pdf';
const temp = `dist/.slides-${process.pid}.pdf`;
const args = ['slides/deck.md', '--theme-set', 'slides/theme.css', '--html', '--allow-local-files', '--pdf', '-o', temp];

if (process.platform === 'darwin') {
  if (process.env.CODEX_SANDBOX === 'seatbelt') throw new Error('PDF export requires a normal macOS session.');
  const edge = join(homedir(), '.local/bin/codex-chart-edge');
  accessSync(edge, constants.X_OK);
  args.push('--browser-path', edge);
}
execFileSync('marp', args, { stdio: 'inherit' });
renameSync(temp, target);
