#!/usr/bin/env node
// Do the two engines agree?  Node, no packages.
//
//   node tools/agree.mjs           the engine in site/engine.js with the data in data/
//   node tools/agree.mjs --page    the engine and the data that are INSIDE site/index.html
//                                  (the shipped file itself), against the same expectations
//   node tools/agree.mjs --page FILE.html
//
// (a) data/expected.json (made by tools/bills.py): the operative text today, the charter,
//     lint, each bill and each spoiled variant: accepted or refused with the same error,
//     the same sha256 of each changed provision, the same falling tests, the same lint.
// (b) data/agree.json (made by tools/agree_dump.py with tools/check.py): the sha256 of the
//     operative text of each provision on each day on which something changes, and the
//     day before each.
// (c) blame: the runs in force, read from the text as ratified and joined, are the
//     operative text, for each provision on each of those days.
// (d) more: the sha256 of the engine against node:crypto; report() against outcome();
//     the rule counts of data/powers.json (if it is there).
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const read = f => JSON.parse(readFileSync(join(ROOT, f), 'utf8'));
const args = process.argv.slice(2);
const pageMode = args.includes('--page');
const pageFile = pageMode ? resolve(args[args.indexOf('--page') + 1] ?? join(ROOT, 'site/index.html')) : null;

let failed = false;
const check = (ok, label) => { failed ||= !ok; console.log(`   ${ok ? 'OK  ' : 'FAIL'} ${label}`); return ok; };
const done = () => { console.log('\nRESULT: ' + (failed ? 'FAIL' : 'all checks passed')); process.exit(failed ? 1 : 0); };

// ---------- where the engine and the data come from ----------
let ENG, provisions, supersession, charter, bills, rules = null;
const diskBills = () => readdirSync(join(ROOT, 'data/bills')).filter(f => f.endsWith('.json')).sort().map(f => read('data/bills/' + f));
if (pageMode) {
  console.log(`TWO ENGINES, the shipped page: ${pageFile}`);
  if (!existsSync(pageFile)) { check(false, 'the page is there (run python3 site/build.py)'); done(); }
  const html = readFileSync(pageFile, 'utf8');
  console.log(`\n0. THE PAGE: ${Buffer.byteLength(html)} bytes`);
  const dm = /<script type="application\/json" id="us-data">([\s\S]*?)<\/script>/.exec(html);
  const a = html.indexOf('/*ENGINE-BEGIN*/'), b = html.indexOf('/*ENGINE-END*/');
  if (!check(!!dm && a >= 0 && b > a, 'the page has the data block and the engine block')) done();
  const src = html.slice(a + '/*ENGINE-BEGIN*/'.length, b);
  const disk = readFileSync(join(ROOT, 'site/engine.js'), 'utf8');
  check(src.trim() === disk.trim(), 'the engine in the page is site/engine.js, byte for byte' + (src.trim() === disk.trim() ? '' : ' (run python3 site/build.py again)'));
  ENG = await import('data:text/javascript;base64,' + Buffer.from(src, 'utf8').toString('base64'));
  const D = JSON.parse(dm[1]);
  ({ provisions, supersession, charter, bills } = D);
  rules = D.rules ?? null;
  check(isDeepStrictEqual(provisions.provisions, read('data/provisions.json').provisions), 'the provisions in the page are data/provisions.json');
  check(isDeepStrictEqual(supersession.entries, read('data/supersession.json').entries), 'the supersession entries in the page are data/supersession.json');
  check(isDeepStrictEqual(charter, read('data/charter.json')), 'the charter in the page is data/charter.json');
  check(isDeepStrictEqual([...bills].sort((x, y) => (x.name < y.name ? -1 : 1)), diskBills().sort((x, y) => (x.name < y.name ? -1 : 1))), `the ${bills.length} bills in the page are the files of data/bills`);
  // no network: the page must not name an outside resource that a browser would fetch
  const fetches = [...html.matchAll(/<(?:script|link|img|iframe|source|audio|video)\b[^>]*\b(?:src|href)\s*=\s*["']?(?!#|data:)[^"'>\s]+/gi)].map(m => m[0]);
  const cssUrls = [...html.matchAll(/url\(\s*["']?(?!data:|#)[^)]*\)/gi)].map(m => m[0]);
  const imports = [...html.matchAll(/@import\b[^;]*;|\bimport\s*\(|\bfetch\s*\(|XMLHttpRequest|WebSocket|sendBeacon/g)].map(m => m[0]);
  check(fetches.length === 0 && cssUrls.length === 0 && imports.length === 0, `no outside resource and no network call in the page (${fetches.length} tags, ${cssUrls.length} css url(), ${imports.length} calls)`);
  if (fetches.length + cssUrls.length + imports.length) console.log('        ' + [...fetches, ...cssUrls, ...imports].slice(0, 5).join(' | '));
} else {
  console.log('TWO ENGINES: site/engine.js (JavaScript) against tools/check.py and tools/bills.py (Python)');
  ENG = await import(pathToFileURL(join(ROOT, 'site/engine.js')).href);
  provisions = read('data/provisions.json'); supersession = read('data/supersession.json'); charter = read('data/charter.json');
  bills = diskBills();
  if (existsSync(join(ROOT, 'data/rules'))) {
    rules = [];
    for (const p of provisions.provisions) {
      const f = `data/rules/${p.name}.json`;
      if (existsSync(join(ROOT, f))) rules.push(read(f));
    }
  }
}
const E = ENG.makeEngine({ provisions, supersession, charter });
const nodeSha = b => (b === null ? null : createHash('sha256').update(b).digest('hex'));

// ---------- (a) data/expected.json ----------
console.log('\n(a) OUTCOMES: data/expected.json (written by the Python engine, tools/bills.py)');
const expected = read('data/expected.json');
const today = E.stateOn(charter.today);
check(expected.format === 1 && expected.today === charter.today, `format 1, the same \`today\` (${charter.today})`);
check(isDeepStrictEqual(expected.constitution, [...today].map(([n, t]) => ({ prov: n, sha256: ENG.sha256(t) }))), `operative text today: ${today.size} provisions, the same sha256 for each`);
check(isDeepStrictEqual(expected.charter, { tests: charter.tests.length, fall_today: E.falling(today) }), `charter: ${charter.tests.length} tests, ${E.falling(today).length} do not hold today`);
const lt = E.lintState(today);
check(isDeepStrictEqual(expected.lint_today, lt), `lint today: ${lt.refs} references, ${lt.dangling.length} dangling`);
check(bills.length === expected.bills.length, `${bills.length} bills here, ${expected.bills.length} in data/expected.json`);
const why = (got, want) => {
  if (got.accepted !== want.accepted) return `accepted ${got.accepted}, expected ${want.accepted}`;
  for (const k of Object.keys(want)) if (!isDeepStrictEqual(got[k], want[k])) return `\`${k}\` is different: ${JSON.stringify(got[k]).slice(0, 300)} / expected ${JSON.stringify(want[k]).slice(0, 300)}`;
  return 'different keys';
};
let same = 0, shaN = 0, fallN = 0;
for (const b of expected.bills) {
  const bill = bills.find(x => x.name === b.name);
  if (!bill) { check(false, `bill ${b.name}: not here`); continue; }
  const got = E.outcome(bill), ok = isDeepStrictEqual(got, b.outcome);
  same += ok;
  if (ok && got.accepted) { shaN += got.changed.length; fallN += got.fall.length; }
  if (!ok) check(false, `bill ${b.name}: ${why(got, b.outcome)}`);
}
check(same === expected.bills.length, `${same} of ${expected.bills.length} bills: the same outcome (${shaN} changed provisions with the same sha256, ${fallN} falling tests with the same names)`);
same = 0;
const kinds = {};
let refusedSame = 0, acceptedSame = 0;
for (const v of expected.variants) {
  const got = E.outcome(v.bill), ok = isDeepStrictEqual(got, v.outcome);
  same += ok;
  if (ok && !got.accepted) { refusedSame++; kinds[got.error.kind] = (kinds[got.error.kind] ?? 0) + 1; }
  if (ok && got.accepted) acceptedSame++;
  if (!ok) check(false, `variant ${v.name}: ${why(got, v.outcome)}`);
}
const refused = expected.variants.filter(v => !v.outcome.accepted).length;
check(same === expected.variants.length, `${same} of ${expected.variants.length} variants: the same outcome`);
check(refusedSame === refused, `${refusedSame} of ${refused} spoiled variants refused with the same error object (kind, clause, provision, count, nearest, message)`);
console.log(`        kinds: ${Object.entries(kinds).sort((x, y) => y[1] - x[1]).map(([k, n]) => `${k} ${n}`).join(', ')}`);
check(acceptedSame === expected.variants.length - refused, `${acceptedSame} of ${expected.variants.length - refused} accepted variants: the same sha256, falling tests and lint`);

// ---------- (b) data/agree.json ----------
console.log('\n(b) OPERATIVE TEXT ON EACH DAY: data/agree.json (written by tools/agree_dump.py with tools/check.py)');
let agree = null;
if (!check(existsSync(join(ROOT, 'data/agree.json')), 'data/agree.json is there (python3 tools/agree_dump.py)')) done();
agree = read('data/agree.json');
check(isDeepStrictEqual(agree.provisions, E.names), `the same ${E.names.length} provisions in the same order`);
check(isDeepStrictEqual(agree.change_days, E.days), `the same ${E.days.length} days on which something changes (${E.days[0]} .. ${E.days[E.days.length - 1]})`);
const before = d => { const x = new Date(Date.UTC(Math.floor(d / 10000), Math.floor(d / 100) % 100 - 1, d % 100 - 1)); return x.getUTCFullYear() * 10000 + (x.getUTCMonth() + 1) * 100 + x.getUTCDate(); };
const wantDays = [...new Set([...E.days, ...E.days.map(before), 99999999])].sort((x, y) => x - y);
check(isDeepStrictEqual(agree.days.map(d => d.day), wantDays), `${agree.days.length} days in the file: each change day, the day before each, and 99999999`);
let texts = 0, bad = 0, shaBad = 0, bytesBad = 0;
for (const d of agree.days) {
  let bytes = 0;
  E.names.forEach((n, i) => {
    const t = E.textOn(n, d.day), h = ENG.sha256(t);
    texts++; bytes += t === null ? 0 : t.length;
    if (h !== nodeSha(t)) shaBad++;
    if (h !== d.sha256[i]) { bad++; if (bad <= 5) console.log(`        different: ${n} on ${d.day}`); }
  });
  if (agree.bytes[String(d.day)] !== bytes) bytesBad++;
}
check(bad === 0, `${texts - bad} of ${texts} texts (provision x day): the same sha256 from the two engines`);
check(bytesBad === 0, `the same number of bytes in force on each of the ${agree.days.length} days`);

// ---------- (c) blame ----------
console.log('\n(c) BLAME: the runs in force, read from their sources and joined, are the operative text');
let bl = 0, blBad = 0, runsLive = 0, runsGone = 0, order = 0, notes = 0;
const eq = (a, b) => (a === null || b === null ? a === b : Buffer.from(a).equals(Buffer.from(b)));
for (const d of agree.days) for (const n of E.names) {
  const b = E.blame(n, d.day), t = E.textOn(n, d.day), h = E.H.get(n);
  bl++;
  let ok = eq(E.blameText(n, d.day), t) && (b.status === 'in-force') === (t !== null);
  // the runs cover the text as ratified with no hole and no overlap
  if (b.status !== 'not-yet') {
    let at = 0;
    for (const r of b.runs) { if (r.start !== at || r.end <= r.start) order++; at = r.end; }
    if (at !== h.printed.length) order++;
    for (const r of b.runs) {
      if (r.live) runsLive++; else { runsGone++; if (!(r.by >= 1 && r.day <= d.day && r.day >= E.amendDay[r.by] && typeof r.why === 'string')) ok = false; }
    }
    if (b.status === 'repealed' && b.runs.some(r => r.live)) ok = false;
  } else if (d.day >= h.day) ok = false;
  for (const x of b.notes) { notes++; if (!(x.start < x.end && x.day <= d.day)) ok = false; }
  if (!ok) { blBad++; if (blBad <= 5) console.log(`        different: ${n} on ${d.day}`); }
}
check(blBad === 0, `${bl - blBad} of ${bl} (provision x day): blame gives the operative text (${runsLive} runs in force, ${runsGone} superseded runs, each with its amendment)`);
check(order === 0, 'the runs cover the text as ratified with no hole and no overlap');
{
  // each superseded run names the words that data/supersession.json names
  let ok = true, n = 0;
  for (const e of supersession.entries) {
    const b = E.blame(e.in, 99999999), h = E.H.get(e.in);
    const eby = e.by ?? null;
    if (e.kind !== 'strike' && e.kind !== 'repeal') {
      const x = b.notes.filter(r => r.by === eby && r.why === e.why && r.kind === e.kind && (!Number.isInteger(e.day) || r.day === e.day));
      const words = Buffer.concat(x.map(r => Buffer.from(h.printed.subarray(r.start, r.end)))).toString();
      ok &&= words.startsWith(e.from) && words.endsWith(e.through); n++;
    } else {
      const x = b.runs.filter(r => !r.live && r.by === eby && r.why === e.why && (!Number.isInteger(e.day) || r.day === e.day));
      const words = Buffer.concat(x.map(r => Buffer.from(h.printed.subarray(r.start, r.end)))).toString();
      ok &&= x.length > 0 && (e.kind === 'repeal' ? words === Buffer.from(h.printed).toString() : words.startsWith(e.from) && words.endsWith(e.through)); n++;
    }
  }
  check(ok, `${n} of ${supersession.entries.length} entries of data/supersession.json: blame gives the same words, amendment and reason`);
}

// ---------- (d) more ----------
console.log('\n(d) MORE');
check(shaBad === 0 && ENG.sha256(new Uint8Array(0)) === nodeSha(Buffer.alloc(0)) && [55, 56, 63, 64, 65, 119, 120, 1000].every(n => { const b = new Uint8Array(n).map((_, i) => (i * 7 + n) & 255); return ENG.sha256(b) === nodeSha(b); }),
  `sha256 of the engine is the sha256 of node:crypto (${texts} texts and 9 block-edge cases)`);
{
  // report() (what the page shows) against outcome(): the "after" text has the sha256 of the outcome,
  // and the runs that stay, read from the "before" text, are the "after" text
  let ok = true, n = 0;
  for (const b of [...bills, ...expected.variants.map(v => v.bill)]) {
    const r = E.report(b), o = E.outcome(b);
    ok &&= isDeepStrictEqual(r.outcome, o);
    for (const v of r.views) {
      n++;
      const want = o.changed.find(c => c.prov === v.prov);
      ok &&= !!want && ENG.sha256(v.after) === want.sha256;
      const kept = Buffer.concat(v.runs.filter(x => x.live).map(x => Buffer.from(v.base.subarray(x.start, x.end))));
      ok &&= v.after === null ? kept.length === 0 : kept.equals(Buffer.from(v.after));
    }
  }
  check(ok, `report() for the page: ${n} before/after views of ${bills.length + expected.variants.length} bills agree with outcome()`);
}
if (rules && existsSync(join(ROOT, 'data/powers.json'))) {
  const P = read('data/powers.json');
  const all = [];
  for (const f of rules) {
    const h = E.H.get(f.prov);
    for (const r of f.rules) { const q = ENG.toBytes(r.q); all.push({ ...r, prov: f.prov, pos: ENG.indexOf(h.printed, q), len: q.length }); }
  }
  check(all.length === P.rules && all.every(r => r.pos >= 0), `${all.length} rules, each quotation is in the text as ratified (data/powers.json: ${P.rules})`);
  const st = {};
  for (const r of all) { const s = E.spanStatus(r.prov, P.days[P.days.length - 1].day, r.pos, r.len); st[s] = (st[s] ?? 0) + 1; }
  check(isDeepStrictEqual(st, P.today), `rules in force today: ${JSON.stringify(st)} = data/powers.json`);
  let cells = 0, cbad = 0;
  for (const d of P.days) for (const [actor, c] of Object.entries(d.actors)) for (const k of P.counted_kinds) {
    cells++;
    const n = all.filter(r => r.who === actor && r.k === k && E.spanStatus(r.prov, d.day, r.pos, r.len) === 'in force').length;
    if (n !== c[k]) { cbad++; if (cbad <= 5) console.log(`        different: ${actor} ${k} on ${d.day}: ${n} / ${c[k]}`); }
  }
  check(cbad === 0, `${cells - cbad} of ${cells} counts of data/powers.json (actor x kind x day) are the counts of the JavaScript engine`);
} else console.log('   --   data/rules or data/powers.json is not there: rule counts not compared');

done();
