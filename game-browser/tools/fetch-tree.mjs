// Pulls the big scanned fir (CC0, Poly Haven, about 490 MB) into the folder it is run from, for tools/tree.py to photograph.
// The game only ships the photographs, so the download can be deleted afterwards.
import fs from 'node:fs'; import path from 'node:path'; import { Readable } from 'node:stream'; import { pipeline } from 'node:stream/promises';
const UA = { headers: { 'User-Agent': 'asset-fetch/1.0' } }, id = process.argv[2] || 'fir_tree_01';
const get = async (u, f) => { if (fs.existsSync(f)) return; fs.mkdirSync(path.dirname(f), { recursive: true }); const r = await fetch(u, UA); if (!r.ok) throw Error(r.status + ' ' + f); await pipeline(Readable.fromWeb(r.body), fs.createWriteStream(f + '.part')); fs.renameSync(f + '.part', f) };
const j = await (await fetch('https://api.polyhaven.com/files/' + id, UA)).json(), g = j.gltf['1k'].gltf; await get(g.url, 'tree.gltf'); await Promise.all(Object.entries(g.include).map(([p, i]) => get(i.url, p)));
const G = JSON.parse(fs.readFileSync('tree.gltf')); for (const n of G.nodes) { if (n.mesh == null) continue; let t = 0, a; for (const p of G.meshes[n.mesh].primitives) { t += G.accessors[p.indices].count / 3; a = G.accessors[p.attributes.POSITION] } console.log(n.name, t | 0, a.min.map(v => v.toFixed(2)).join(), a.max.map(v => v.toFixed(2)).join()) } console.log(G.materials.map(m => m.name + ' ' + m.alphaMode).join(' | '));
