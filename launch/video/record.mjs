// Record the cloth: step the slider through every day, screenshot each, via the Chrome DevTools protocol.
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
const V = process.argv[2], W = 1080, H = 1350;
const chrome = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ['--headless=new', '--remote-debugging-port=9333', `--window-size=${W},${H}`, `--user-data-dir=${V}/profile`,
   '--hide-scrollbars', '--force-device-scale-factor=1', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws; for (let i = 0; i < 50; i++) { try { const t = await (await fetch('http://127.0.0.1:9333/json')).json();
  const p = t.find(x => x.type === 'page'); if (p) { ws = new WebSocket(p.webSocketDebuggerUrl); break; } } catch {} await sleep(200); }
await new Promise(r => ws.onopen = r);
let id = 0; const wait = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); } };
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async x => { const r = await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true });
  if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails)); return r.result.result.value; };
await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
await send('Page.navigate', { url: `file://${V}/page.html` }); await sleep(2500);
await ev(`document.fonts.ready.then(()=>1)`);
const n = await ev(`(()=>{
  const fig=document.querySelector('figure.cloth');
  const st=document.createElement('style');st.textContent=\`
    body>*{display:none!important} body{margin:0;background:#fff}
    #vid{display:flex!important;flex-direction:column;justify-content:flex-start;box-sizing:border-box;width:${W}px;height:${H}px;padding:48px 64px}
    #vid h1{font:500 50px/1.05 Newsreader,Georgia,serif;margin:0 0 6px;color:#14161a}
    #vid .s{font:400 26px/1.4 "IBM Plex Sans",sans-serif;color:#5b6068;margin:0 0 18px}
    #vid figure{margin:0!important;font-size:22px} #vid .cl-play,#vid .cl-how,#vid .caveat,#vid .cl-top{display:none!important}
    #vid .threads{margin-top:10px;gap:3px!important} #vid .th{height:8px!important} #vid .th i.cut{background:repeating-linear-gradient(135deg,var(--c) 0 3px,transparent 3px 8px)!important} #vid .cl-read{font-size:26px!important;line-height:1.35;margin-top:16px}
    #vid .cl-ev{font-size:23px!important;min-height:3.2em} #vid .key{font-size:19px!important}
    #vid .date{font:600 72px/1 "IBM Plex Sans",sans-serif;color:#14161a;margin:4px 0 8px;letter-spacing:-.02em}
    #vid .foot{font:400 20px/1.4 "IBM Plex Sans",sans-serif;color:#5b6068;margin-top:auto;padding-top:18px;border-top:1px solid #dcdde0}\`;
  document.head.appendChild(st);
  const v=document.createElement('div');v.id='vid';
  v.innerHTML='<h1>The US Constitution, 1788 to 1992</h1><p class="s">Each thread is one provision, coloured by when it was ratified. Hatched words were cut by a later amendment.</p><div class="date" id="vd"></div>';
  v.appendChild(fig);
  const f=document.createElement('p');f.className='foot';f.innerHTML='We the Provers · the US Constitution in Lean · after Leanvidhan’s cloth (leanvidhan.kuber.studio) · cuts follow our supersession map, not a legal ruling';
  v.appendChild(f);document.body.appendChild(v);
  return +document.getElementById('cl-day').max+1;})()`);
const captions = [];
for (let i = 0; i < n; i++) {
  await ev(`(()=>{const s=document.getElementById('cl-day');s.value=${i};s.dispatchEvent(new Event('input'));
    document.getElementById('vd').textContent=document.getElementById('cl-date').textContent.replace(/^\\d+ \\w+ /,'');return 1})()`);
  await sleep(120);
  const shot = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(`${V}/frames/f${String(i).padStart(3, '0')}.png`, Buffer.from(shot.result.data, 'base64'));
  captions.push(await ev(`document.getElementById('cl-ev').textContent.trim()`));
}
writeFileSync(`${V}/frames/captions.json`, JSON.stringify(captions, null, 1));
console.log('frames', n); ws.close(); chrome.kill();
