// one muted, off-screen Chrome with its own empty profile, kept open for quick shots; quits itself after 25 idle minutes
import p from 'puppeteer-core'; import {hisMouse} from './his-mouse.mjs'; import fs from 'node:fs'; const f=process.argv[2];
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist','--mute-audio','--hide-scrollbars','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']});
hisMouse(b); fs.writeFileSync(f,b.wsEndpoint()); setInterval(async()=>{ if(Date.now()-fs.statSync(f).mtimeMs>25*60e3){ await b.close(); process.exit() } },60000);
