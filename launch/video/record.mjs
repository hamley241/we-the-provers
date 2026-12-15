// Record the cloth video: one frame for each day of the cloth on the built page, then one ending card, via the
// Chrome DevTools protocol. Writes DIR/frames/fNNN.png and DIR/frames/plan.json (the note of each frame).
// Every number comes from the page's own data (D.cloth, which launch/build.py checks); the short note on each
// amendment (G below) is written by hand.
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
const V = process.argv[2], W = 1080, H = 1350;
// The data of the page (the same parse as tools/quote_selftest.mjs), and the cloth helpers of launch/page.html.
const D = JSON.parse(readFileSync(`${V}/page.html`, 'utf8').match(/const D=(\{.*?\});\n/s)[1]);
const CL = D.cloth, TH = CL.threads;
const MON = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const date = d => `${d % 100} ${MON[Math.floor(d / 100) % 100 - 1]} ${Math.floor(d / 1e4)}`;
const sum = (t, f) => t.r.reduce((a, [c, d]) => a + (f(d) ? c : 0), 0), len = t => sum(t, () => true);
const group = l => { const m = new Map(); l.forEach(e => { const k = [e.by, e.op, e.title].join('|'); m.has(k) ? m.get(k).words += e.words : m.set(k, { ...e }); }); return [...m.values()]; };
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

// The short note for each amendment: what it is about, in a few plain words (hand-written).
const G = { 11: 'limits suits against States in federal court', 12: 'separate electoral votes for President and Vice President',
  13: 'ends slavery, except as punishment for crime', 14: 'citizenship, due process, equal protection', 15: 'no denial of the vote by race',
  16: 'federal income tax', 17: 'Senators elected by the people', 18: 'Prohibition', 19: 'women’s right to vote',
  20: 'new dates for terms to begin', 21: 'repeals Prohibition', 22: 'no one elected President more than twice',
  23: 'electors for Washington, D.C.', 24: 'no poll tax in federal elections', 25: 'presidential succession and disability',
  26: 'right to vote at 18', 27: 'delays changes to the pay of Congress' };

const n = await ev(`(()=>{
  const fig=document.querySelector('figure.cloth');
  const st=document.createElement('style');st.textContent=\`
    body>*{display:none!important} body{margin:0;background:#fff}
    #vid{display:flex!important;flex-direction:column;box-sizing:border-box;width:${W}px;height:${H}px;padding:40px 56px 30px;color:#14161a}
    #vid .v-k{font:500 22px/1.2 "IBM Plex Mono",monospace;letter-spacing:.08em;text-transform:uppercase;color:#5b6068;margin:0 0 10px}
    #vid h1{font:500 58px/1.05 Newsreader,Georgia,serif;margin:0 0 10px}
    #vid .v-s{font:400 28px/1.3 "IBM Plex Sans",sans-serif;color:#41454c;margin:0 0 16px}
    #vid .v-date{font:600 34px/1 "IBM Plex Mono",monospace;color:#5b6068;margin:0 0 6px}
    #vid .v-g{font:600 44px/1.12 "IBM Plex Sans",sans-serif;margin:0 0 6px;min-height:1.15em}
    #vid .v-x{font:400 34px/1.25 "IBM Plex Sans",sans-serif;color:#41454c;margin:0;min-height:1.3em}
    #vid figure{margin:0!important} #vid .cl-play,#vid .cl-how,#vid .caveat,#vid .cl-top,#vid .cl-read,#vid .cl-ev{display:none!important}
    #vid .threads{margin-top:14px;gap:2px!important;padding:8px 0} #vid .th{height:8px!important;transition:none!important} #vid .th.no{display:none!important}
    #vid .th i,#vid .th u{transition:none!important}
    #vid .th i.cut,#vid .th i.gone{background:repeating-linear-gradient(135deg,var(--c) 0 4px,transparent 4px 9px)!important;opacity:.9!important}
    #vid .th u{border:2px dotted #14161a!important;top:-3px!important;bottom:-3px!important}
    #vid .th.hi{outline:3px solid #b77900;outline-offset:2px} #vid .key .ch{outline:3px solid #b77900;outline-offset:-3px}
    #vid .key{font-size:27px!important;gap:4px 20px!important;margin-top:12px!important;color:#41454c!important} #vid .key i{width:22px!important;height:22px!important}
    #vid .key .hx{background:repeating-linear-gradient(135deg,#41454c 0 4px,transparent 4px 9px)!important} #vid .key .dt{border:2px dotted #14161a!important}
    #vid .v-c{display:flex;gap:40px;margin-top:14px}
    #vid .v-c div{flex:1} #vid .v-c b{display:block;font:600 72px/1 "IBM Plex Sans",sans-serif} #vid .v-c span{font:400 30px/1.25 "IBM Plex Sans",sans-serif;color:#41454c}
    #vid .v-end{display:none} #vid.fin .v-end{display:block} #vid.fin .v-live{display:none!important} #vid.fin .v-s,#vid.fin .key{display:none!important} #vid .v-foot{display:none} #vid.fin .v-foot{display:block}
    #vid .v-end h2{font:600 50px/1.1 "IBM Plex Sans",sans-serif;margin:18px 0 10px} #vid .v-end p{font:400 32px/1.3 "IBM Plex Sans",sans-serif;color:#2c2f35;margin:0 0 12px}
    #vid .v-end .lean{font-weight:500;color:#14161a} #vid .v-end .q{font-size:26px;color:#5b6068} #vid .v-end .u{font:500 32px "IBM Plex Mono",monospace;color:#1f4cb8}
    #vid .v-foot{font:400 22px/1.35 "IBM Plex Sans",sans-serif;color:#5b6068;margin-top:auto;padding-top:12px;border-top:1px solid #dcdde0}\`;
  document.head.appendChild(st);
  const v=document.createElement('div');v.id='vid';
  v.innerHTML='<p class="v-k">We the Provers</p><h1>How much of the 1787 Constitution survives?</h1>'+
    '<p class="v-s">One row per provision; its length is its number of words.</p>'+
    '<div class="v-live"><p class="v-date" id="vd"></p><p class="v-g" id="vg"></p><p class="v-x" id="vx"></p></div>';
  v.appendChild(fig);
  v.insertAdjacentHTML('beforeend','<div class="v-c v-live"><div><b id="c1"></b><span>of 1787’s words survive (our map)</span></div><div><b id="c2"></b><span>of today’s text is from 1787</span></div></div>'+
    '<div class="v-end" id="vend"></div>'+
    '<p class="v-foot">After Leanvidhan’s cloth (leanvidhan.kuber.studio). The cuts follow our supersession map, not a court ruling.</p>');
  document.body.appendChild(v);
  document.getElementById('cl-key').innerHTML=${JSON.stringify(CL.eras)}.map((e,k)=>'<span><i style="background:var(--e'+k+')"></i>'+e+'</span>').join('')+
    '<span><i class="hx"></i>cut</span><span><i class="dt"></i>kept, but expired or read differently</span><span><i class="ch"></i>changed on this date</span>';
  return +document.getElementById('cl-day').max+1;})()`);
if (n !== CL.days.length) throw new Error('the slider and the data disagree');

const ord = k => k + (k % 100 >= 11 && k % 100 <= 13 ? 'th' : ['th', 'st', 'nd', 'rd'][k % 10] || 'th');
const romanTo = s => { const v = { I: 1, V: 5, X: 10 }; let t = 0; for (let j = 0; j < s.length; j++) { const a = v[s[j]], b = v[s[j + 1]] || 0; t += a < b ? -a : a; } return t; };
const art = s => s.replace(/^Article ([IVX]+), Section (\d+)$/, 'Art. $1 §$2').replace(/^Amendment ([IVX]+)$/, (_, r) => `the ${ord(romanTo(r))} Amendment`);
const words = k => `${k.toLocaleString('en-US')} word${k === 1 ? '' : 's'}`;
const plan = []; let prev = null;
for (let i = 0; i < n; i++) {
  const day = CL.days[i], live = TH.filter(t => t.d <= day);
  const sig = await ev(`(()=>{const s=document.getElementById('cl-day');s.value=${i};s.dispatchEvent(new Event('input'));
    return [...document.querySelectorAll('#threads .th')].map(el=>el.className.replace(' hi','')+[...el.children].map(c=>c.className).join(','));})()`);
  const f = { day, date: date(day), sig,
    op: live.reduce((a, t) => a + sum(t, d => d > day), 0),
    old: live.filter(t => t.e === 0).reduce((a, t) => a + sum(t, d => d > day), 0),
    all: TH.filter(t => t.e === 0).reduce((a, t) => a + len(t), 0),
    add: TH.filter(t => t.d === day && t.e > 0).map(t => ({ t: t.t, w: len(t) })),
    events: group(CL.events[i].list) };
  let g = '', x = [];
  if (i === 0) { g = 'The ninth State ratifies'; x = [`The text of 1787: ${words(f.all)}`]; }
  else {
    const nums = f.add.map(a => romanTo(a.t.replace(/^Amendment /, '')));
    if (nums.length > 2) g = `Bill of Rights (Amendments ${nums[0]}–${nums[nums.length - 1]})`;
    else if (nums.length) g = nums.map(k => `${ord(k)} Amendment: ${G[k]}`).join('; ');
    else if (f.events.every(e => e.op === 'expired')) g = `${f.events.length === 2 ? 'Two clauses' : 'A clause'} of 1787 expire by their own terms`;
    else if (f.events.length && f.events.every(e => e.by === 20)) g = '20th Amendment: Section 2 takes effect';
    else throw new Error(`no note for ${f.date}`);
    if (f.add.length) x.push(`+${words(f.add.reduce((a, b) => a + b.w, 0))}`);
    for (const e of f.events) x.push({
      omit: `repeals ${art(e.title)} (${words(e.words)})`,
      splice: `cuts ${words(e.words)} of ${art(e.title)}`,
      modified: `changes how ${words(e.words)} of ${art(e.title)} are read`,
      expired: `${words(e.words)} of ${art(e.title)} expire`}[e.op]);
  }
  const hi = prev ? f.sig.map((s, k) => s !== prev[k]) : f.sig.map(() => false);
  prev = f.sig;
  await ev(`(()=>{const hi=${JSON.stringify(hi)};document.querySelectorAll('#threads .th').forEach((el,k)=>el.classList.toggle('hi',hi[k]&&!el.classList.contains('no')));
    document.getElementById('vd').textContent=${JSON.stringify(f.date)};
    document.getElementById('vg').textContent=${JSON.stringify(g)};
    document.getElementById('vx').textContent=${JSON.stringify(x.join(' · '))};
    document.getElementById('c1').textContent=Math.round(${f.old}/${f.all}*100)+'%';
    document.getElementById('c2').textContent=Math.round(${f.old}/${f.op}*100)+'%';return 1})()`);
  await sleep(120);
  const shot = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(`${V}/frames/f${String(i).padStart(3, '0')}.png`, Buffer.from(shot.result.data, 'base64'));
  plan.push({ date: f.date, note: [g, ...x].join(' · '), old: f.old, all: f.all, op: f.op,
    prohibition: f.add.some(a => a.t === 'Amendment XVIII') || f.events.some(e => e.op === 'omit') });
}
// The ending card: the cloth of the last day, and the two numbers that the counters showed.
const L = plan[plan.length - 1], pc = (a, b) => Math.round(a / b * 100), fm = k => k.toLocaleString('en-US');
await ev(`(()=>{document.querySelectorAll('#threads .th').forEach(el=>el.classList.remove('hi'));document.getElementById('vid').classList.add('fin');
  document.getElementById('vend').innerHTML=${JSON.stringify(
    `<h2>${pc(L.old, L.all)}% of the words of 1787 survive under our map.</h2>` +
    `<p>But they are only ${pc(L.old, L.op)}% of the surviving text today: ${fm(L.old)} of ${fm(L.op)} words.</p>` +
    `<p class="lean">The text is modeled in Lean 4; the Lean kernel checks that every cut and repeal fits the text.</p>` +
    `<p class="q">Survive: not cut or repealed under our map. Words that expired, or that a later amendment reads differently, still count.</p>` +
    `<p class="u">hamley241.github.io/we-the-provers</p>`)};return 1})()`);
await sleep(120);
const shot = await send('Page.captureScreenshot', { format: 'png' });
writeFileSync(`${V}/frames/f${String(n).padStart(3, '0')}.png`, Buffer.from(shot.result.data, 'base64'));
plan.push({ date: 'end', note: 'ending card', end: true });
writeFileSync(`${V}/frames/plan.json`, JSON.stringify(plan, null, 1));
console.log('frames', n + 1); ws.close(); chrome.kill();
