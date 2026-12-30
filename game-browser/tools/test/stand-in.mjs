#!/usr/bin/env node
// Not Claude. Answers in the same format as `claude -p`, so the game's side of the conversation can be tested without a sign-in.
//   PORT=4178 CLAUDE_BIN=tools/test/stand-in.mjs node server.js   (SLOW=20000 to take its time)
if (process.argv[2] === 'auth') { console.log(JSON.stringify({ loggedIn: true })); process.exit(0) }
const T = '(stand-in)', jobs = ['baker', 'clerk', 'planner', 'janitor', 'senator', 'owner', 'officer', 'columnist', 'medic', 'founder', 'politician', 'soldier'];
const say = (p, x) => { const m = [...p.matchAll(/<player>([\s\S]*?)<\/player>/g)].at(-1)?.[1]?.trim(); return `${T} ${m ? `You said “${m.slice(0, 60)}”. ` : ''}${x}` };
const fx = [{ k: 'belief', d: 3 }, { k: 'unrest', d: -2 }];
const R = [
  [/Before the film starts/, p => ({ name: 'Standing', motto: 'We are only testing.', nations: ['Aldmoor', 'Brask', 'Cullen', 'Dorne Vale'].map((n, i) => ({ name: n, title: ['Chair', 'Duke', 'Marshal', 'Abbot'][i], leader: 'Leader ' + i, persona: 'polite, tired, armed' })), people: jobs.map((job, i) => ({ job, first: 'Test' + i, last: 'Person' + i, age: 30 + i, want: 'a sit down', secret: 'hides the good biscuits', habit: 'counts stairs' })), line: say(p, 'Is that it?') })],
  [/"options":\[3 of/, () => ({ title: T + ' A crate has arrived', from: 'The harbour', body: 'It is a crate. Nobody ordered it. It is humming.', options: [1, 2, 3].map(i => ({ t: 'Option ' + i, s: 'It seems fine', effects: fx, after: 'It was not fine.' })) })],
  [/"lean":\{/, p => ({ name: T + ' Act', reading: say(p, 'The clerks have underlined it.'), lean: { workers: 20, owners: -30, officers: 0, faithful: 5, writers: 10 }, effects: fx, daily: [], after: 'Nothing happened, loudly.' })],
  [/"act":one of/, p => ({ say: say(p, 'My country agrees with half of that.'), effects: fx, act: 'none', memory: 'they were short with me', end: false })],
  [/"truth":0-100/, () => ({ truth: 40, reach: 70, edited: T + ' BREAD FINE', reaction: 'Forty people read it aloud. One of them could read.', letter: 'Sir, I am bread. Yours, a loaf.', effects: fx })],
  [/question, under 40 words/, p => ({ say: say(p, 'Marta: who buys it twice?') })],
  [/verdict under 45 words/, p => ({ say: say(p, 'We are in.'), invest: true, company: { name: T + ' Ltd', product: 'spare minutes', price: 20, needs: ['coal'], scandal: 30, money: 900 } })],
  [/"cheer":-100/, () => ({ cheer: 35, shout: T + ' Louder', sign: 'YES, PROBABLY', effects: fx })],
  [/"swing":-60/, p => ({ say: say(p, 'I could be moved.'), swing: 25, price: 'a door', end: false })],
  [/"orders":\[/, () => ({ orders: [{ unit: 0, x: 40, y: 50, mode: 'advance' }], radio: T + ' Going. Slowly.' })],
  [/"move":index/, () => ({ move: 0, say: T + ' Your go.' })],
  [/"mutter":\[/, () => ({ open: T + ' You are holding somebody else’s hat.', mutter: ['one', 'two', 'three', 'four', 'five'].map(x => `${T} ${x} more hours`), odd: 'The stairs go down twice.', last: 'You left the tap on.' })],
  [/"cause":"the path/, () => ({ cause: T + ' It was signed on a Tuesday. It arrived on you.', line: 'Next.' })],
  [/"memos":\[/, () => ({ memos: Array.from({ length: 8 }, (_, i) => `${T} memo ${i + 1}`) })],
  [/"cards":\[7/, () => ({ cards: Array.from({ length: 7 }, (_, i) => `${T} card ${i + 1}`), last: T + ' last line' })],
  [/"say":"under 45 words"/, p => ({ say: say(p, 'I only do times.') })],
  [/./, p => ({ say: say(p, 'Go on.'), end: false })]
];
let b = ''; process.stdin.on('data', d => { b += d; let i; while ((i = b.indexOf('\n')) >= 0) { const l = b.slice(0, i); b = b.slice(i + 1); let m; try { m = JSON.parse(l) } catch { continue } const p = String(m.message?.content || ''); setTimeout(() => console.log(JSON.stringify({ type: 'result', subtype: 'success', is_error: false, result: JSON.stringify(R.find(([r]) => r.test(p))[1](p)) })), +process.env.SLOW || 350) } });
