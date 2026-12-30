// first.mjs DIR : the first game's own rules (sim.js, people.js), able to run without a browser. DIR gets sim.mjs, people.mjs, core.mjs
import fs from 'node:fs'; import { fileURLToPath } from 'node:url'; const D = process.argv[2], J = fileURLToPath(new URL('../../../sleep-of-nations/public/js/', import.meta.url)), r = f => fs.readFileSync(J + f, 'utf8'); fs.mkdirSync(D, { recursive: true });
const core = r('core.js'), line = q => { const l = core.split('\n').find(l => l.startsWith(q)); if (!l) throw Error('no ' + q); return l };
fs.writeFileSync(D + '/core.mjs', [line('export const clamp ='), line('export const rnd ='), line('const SAID ='), line('export const shuffle ='), line('export function seeded'), line('export function noise2'), line('export const fbm =')].join('\n'));
fs.writeFileSync(D + '/figure.mjs', r('figure.js').split('\n').find(l => l.startsWith('export const SKINS')));
for (const f of ['sim', 'people']) fs.writeFileSync(`${D}/${f}.mjs`, r(f + '.js').replace(/from '\.\/(\w+)\.js'/g, "from './$1.mjs'").replace(/^const (WANT|NAT|CN)\b/gm, 'export const $1').replace(/^const (FF|MF)\b/gm, 'export const $1').replace(/^(\/\/ size, cost.*)$/m, '$1'));
