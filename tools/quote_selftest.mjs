// Tests the quote checker of the launch page (launch/quote.js) on the data inside launch/index.html.
//   node tools/quote_selftest.mjs
// 1. Fixed cases: each answer kind, the state of words that a later amendment replaced or repealed.
// 2. 2000 passages taken from the text at random (fixed seed): each must be found exactly, at its own place, with
//    the state that the per-word days give.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const QUOTE = require('../launch/quote.js');
const html = readFileSync(new URL('../launch/index.html', import.meta.url), 'utf8');
const m = html.match(/const D=(\{.*?\});\n/s);
if (!m) { console.log('FAIL: no data in launch/index.html'); process.exit(1); }
const Q = JSON.parse(m[1]).q;
let bad = 0;
const ok = (c, why) => { if (!c) { bad++; console.log('FAIL: ' + why); } };

const cases = [
  ['We the People of the United States', r => r.kind === 'exact' && r.hits[0].name === 'preamble' && r.hits[0].state === 'in force'],
  ['three fifths of all other Persons', r => r.kind === 'exact' && r.hits[0].name === 'a1_s2' && r.hits[0].state === 'not in force' && r.hits[0].causes.some(c => c.by === 14)],
  ['the manufacture, sale, or transportation of intoxicating liquors', r => r.kind === 'exact' && r.hits[0].name === 'am18' && r.hits[0].state === 'not in force' && r.hits[0].causes.some(c => c.by === 21 && c.op === 'omit')],
  ['A well regulated Militia', r => r.kind === 'exact' && r.hits[0].name === 'am2' && r.hits[0].state === 'in force'],
  ['no person shall be elected to the office of the President more than twice', r => r.kind === 'exact' && r.hits[0].name === 'am22'],
  ['separation of church and state', r => r.kind === 'known' && /Jefferson/.test(r.note)],
  ['all men are created equal', r => r.kind === 'known' && /Declaration/.test(r.note)],
  ['congress shall make no law respecting an establishment of religions', r => r.kind === 'close' && r.hit.name === 'am1' && r.hit.distance === 1 && r.hit.differ[0].op === '~' && r.hit.differ[0].word === 'religion'],
  ['the right of the people to keep and carry arms', r => r.kind === 'close' && r.hit.name === 'am2'],
  ['purple elephants dance on the moon tonight', r => r.kind === 'none'],
  ['We', r => r.kind === 'short'],
  ['WE THE PEOPLE', r => r.kind === 'exact' && r.hits[0].name === 'preamble'],
  ['we the people’s', r => r.kind !== 'exact'],
  // states other than plain: modified, expired, partly
  ['between a State and Citizens of another State', r => r.kind === 'exact' && r.hits.some(h => h.name === 'a3_s2' && h.state === 'modified' && h.notes.some(x => x.by === 11))],
  ['The Migration or Importation of such Persons', r => r.kind === 'exact' && r.hits[0].name === 'a1_s9' && r.hits[0].state === 'expired'],
  ['excluding Indians not taxed, three fifths of all other Persons. The actual Enumeration', r => r.kind === 'exact' && r.hits[0].state === 'partly in force'],
  // every place is returned, each with its own state
  ['shall be determined', r => r.kind === 'exact' && r.hits.length > 1 && new Set(r.hits.map(h => h.state)).size > 1],
  ['of the', r => r.kind === 'exact' && r.hits.length > 100],
  // curly apostrophe, hyphens, numbers in figures
  ['executing it’s inspection Laws', r => r.kind === 'exact' && r.hits[0].name === 'a1_s10'],
  ['two-thirds of both Houses', r => r.kind === 'exact' && r.hits[0].name === 'a5'],
  ['two thirds of the whole', r => r.kind === 'exact'],
  ['attained to the Age of 25 Years', r => r.kind === 'exact' && r.spelled && r.hits[0].name === 'a1_s2'],
  ['thirty-five Years', r => r.kind === 'exact' && r.hits.some(h => h.name === 'a2_s1')],
  // a known phrase only as the phrase, not inside a longer text
  ['all men are created equal today and tomorrow', r => r.kind !== 'known'],
  ['government of the people, by the people, for the people', r => r.kind === 'known' && /Gettysburg/.test(r.note)],
  ['life, liberty, or property', r => r.kind === 'exact' && r.hits.some(h => h.name === 'am5') && r.hits.some(h => h.name === 'am14')],
  // a delayed effect: the 20th Amendment changes Article I, Section 4 on 15 October 1933, not on its ratification day
  ['such Meeting shall be on the first Monday in December', r => r.kind === 'exact' && r.hits[0].name === 'a1_s4' && r.hits[0].causes.every(c => c.by === 20 && c.day === 19331015)],
  // a note that covers part of the query: the expired Migration clause and the Habeas Corpus clause after it
  ['not exceeding ten dollars for each Person. The Privilege of the Writ of Habeas Corpus shall not be suspended', r => r.kind === 'exact' && r.hits[0].state === 'partly expired'],
];
// The sentences that the page shows (QUOTE.explain), and the reader address.
const says = (q, re) => { const x = QUOTE.explain(QUOTE.check(Q, q)); const all = [x.verdict, ...(x.items || []).map(i => i.line), ...x.notes].filter(Boolean).join(' | '); ok(re.test(all), `${JSON.stringify(q)} says: ${all}`); };
says('three fifths of all other Persons', /^This wording appears in Article I, Section 2\. \| No longer operative: replaced by the 14th Amendment, effective 9 July 1868\./);
says('such Meeting shall be on the first Monday in December', /replaced by the 20th Amendment, effective 15 October 1933/);
says('the manufacture, sale, or transportation of intoxicating liquors', /No longer operative: repealed by the 21st Amendment, effective 5 December 1933\./);
says('between a State and Citizens of another State', /Still in the text; the 11th Amendment, effective 7 February 1795, changes how these words work\./);
says('The Migration or Importation of such Persons', /Still in the text, but these words ended by their own terms on 1 January 1808\./);
says('shall be determined', /^This wording appears 2 times, in 2 provisions\..*No longer operative.*Still operative/);
says('attained to the Age of 25 Years', /\(With the number in words, as the text writes it\.\)/);
says('congress shall make no law respecting an establishment of religions', /^Not found as written\. The closest wording is in Amendment I: \| 1 difference: the text has “religion” where you have “religions”\./);
says('separation of church and state', /^Not found in the text of the Constitution\. \| The phrase is linked to a letter of Thomas Jefferson/);
says('purple elephants dance on the moon tonight', /^Not found in the text of the Constitution, and no close wording\./);
// an expired clause and a modified clause in one query: both conditions are said
says('not exceeding ten dollars for each Person. The Privilege of the Writ of Habeas Corpus shall not be suspended, unless when in Cases of Rebellion or Invasion the public Safety may require it. No Bill of Attainder or ex post facto Law shall be passed. No Capitation, or other direct, Tax shall be laid',
  /^This wording appears in Article I, Section 9\. \| Still in the text; some of these words ended by their own terms on 1 January 1808, and the 16th Amendment, effective 3 February 1913, changes how some of these words work\./);
ok(QUOTE.readHref('../site/index.html', '') === '../site/index.html#read', 'the reader address without a date');
ok(QUOTE.readHref('explorer/', '1920-01-01') === 'explorer/#read@19200101', 'the reader address with a date');
ok(QUOTE.readHref('explorer/', 'junk') === 'explorer/#read', 'the reader address with a bad date');
for (const [q, want] of cases) {
  const r = QUOTE.check(Q, q);
  ok(want(r), `${JSON.stringify(q)} gave ${JSON.stringify({ kind: r.kind, name: r.hits?.[0]?.name ?? r.hit?.name, state: r.hits?.[0]?.state, note: r.note })}`);
}

// random passages
let seed = 20261214;
const rnd = n => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed % n; };
const TOK = /[A-Za-z0-9'\-]+/g;
let n = 0;
for (let t = 0; t < 2000; t++) {
  const p = Q.p[rnd(Q.p.length)];
  const tok = [...p.s.matchAll(TOK)];
  if (tok.length < 3) continue;
  const len = 2 + rnd(Math.min(12, tok.length - 1));
  const i = rnd(tok.length - len + 1);
  const quote = p.s.slice(tok[i].index, tok[i + len - 1].index + tok[i + len - 1][0].length);
  const r = QUOTE.check(Q, quote);
  const h = r.kind === 'exact' && r.hits.find(x => x.name === p.n && x.from === tok[i].index);
  ok(h, `${p.n} word ${i}: ${JSON.stringify(quote)} not found at its place (${r.kind})`);
  if (h) {
    const dies = p.r.flatMap(([k, d]) => Array(k).fill(d)).slice(i, i + len);
    const cut = dies.filter(d => d <= Q.today).length;
    const share = kind => { let c = 0; for (let w = i; w < i + len; w++) if (p.m.some(x => x[3] === kind && x[2] <= Q.today && w >= x[0] && w < x[0] + x[1])) c++; return c === 0 ? '' : c === len ? 'all' : 'part'; };
    const ex = share('expired'), md = share('modified');
    const want = cut === len ? 'not in force' : cut ? 'partly in force'
      : ex === 'all' ? 'expired' : ex ? 'partly expired' : md === 'all' ? 'modified' : md ? 'partly modified' : 'in force';
    ok(h.state === want, `${p.n} word ${i}: state ${h.state}, the days give ${want}`);
  }
  n++;
  if (bad > 10) break;
}
console.log(`${cases.length} fixed cases, ${n} random passages`);
console.log(bad ? `RESULT: ${bad} failures` : 'RESULT: all checks passed');
process.exit(bad ? 1 : 0);
