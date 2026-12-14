#!/usr/bin/env node
// A second engine for bills, tests and lint, written from docs/formats.md only.
// It must give the same outcomes as data/expected.json (made by tools/bills.py).
// Node, no packages.  Usage: node tools/expected_check.mjs
import { readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const read = f => JSON.parse(readFileSync(join(ROOT, f), 'utf8'));
const B = s => Buffer.from(s, 'utf8');
const sha = b => (b === null ? null : createHash('sha256').update(b).digest('hex'));
const cut = (t, i, j) => Buffer.concat([t.subarray(0, i), t.subarray(j)]);

// ---- words (docs/formats.md, "Words") ----
function occurrences(t, q, lo = 0) {
  const out = [];
  if (q.length === 0) return out;
  for (let i = t.indexOf(q, lo); i >= 0; i = t.indexOf(q, i + 1)) out.push(i);
  return out;
}
function between(t, i, j) {
  try { return new TextDecoder('utf-8', { fatal: true }).decode(t.subarray(i, j)); } catch { return ''; }
}
function nearest(t, q) {
  let bk = 0, bi = 0;
  for (let i = 0; i < t.length; i++) {
    let k = 0;
    while (k < q.length && i + k < t.length && t[i + k] === q[k]) k++;
    if (k > bk) { bk = k; bi = i; }
  }
  return between(t, bi, Math.min(t.length, bi + bk + 50));
}

// ---- the operative text (docs/formats.md, "The operative text") ----
const prov = read('data/provisions.json').provisions;
const smap = read('data/supersession.json');
const amendDay = {};
for (const p of prov) if (p.name.startsWith('am')) amendDay[+p.name.slice(2)] = p.day;
const H = new Map(); // name -> list of {day, op, pos, len}
{
  const now = new Map();
  for (const p of prov) { H.set(p.name, [{ day: p.day, op: 'create', text: B(p.text) }]); now.set(p.name, B(p.text)); }
  const entries = smap.entries.map((e, k) => [e.day || amendDay[e.by], k, e]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  for (const [day, , e] of entries) {
    const t = now.get(e.in);
    if (e.kind === 'repeal') { H.get(e.in).push({ day, op: 'omit' }); now.set(e.in, null); continue; }
    const from = B(e.from), through = B(e.through);
    const i = t.indexOf(from), j = t.indexOf(through, i) + through.length;
    if (e.kind === 'modified' || e.kind === 'expired') continue;
    H.get(e.in).push({ day, op: 'splice', pos: i, len: j - i });
    now.set(e.in, cut(t, i, j));
  }
}
function stateOn(day) {
  const s = new Map();
  for (const [name, es] of H) {
    let t = null;
    for (const e of es) {
      if (e.day > day) continue;
      t = e.op === 'create' ? e.text : e.op === 'omit' ? null : cut(t, e.pos, e.pos + e.len);
    }
    s.set(name, t);
  }
  return s;
}
const lastEdit = Math.max(...[...H.values()].flat().map(e => e.day));

// ---- bills ----
class Refused extends Error {
  constructor(kind, message, x = {}) { super(message); this.info = { kind, clause: x.clause ?? null, sec: x.sec ?? null, prov: x.prov ?? null, count: x.count ?? null, nearest: x.nearest ?? null, message }; }
}
const NAME = /^[a-z][a-z0-9_]*$/;
const isStr = x => typeof x === 'string';
function applyBill(bill) {
  const day = bill.day;
  if (!Number.isInteger(day)) throw new Refused('format', 'the bill has no day (a number yyyymmdd)');
  if (day < lastEdit) throw new Refused('day', `the bill's day ${day} is before the last edit of the Constitution (${lastEdit})`);
  if (!Array.isArray(bill.clauses) || bill.clauses.length === 0) throw new Refused('format', 'the bill has no clauses');
  const state = stateOn(day), changed = [], steps = [], created = [];
  const touch = n => { if (!changed.includes(n)) changed.push(n); };
  bill.clauses.forEach((c, k) => {
    const isObj = c !== null && typeof c === 'object' && !Array.isArray(c);
    const sec = isObj ? c.sec : undefined;
    if (!isObj || !isStr(sec)) throw new Refused('format', `clause number ${k + 1}: a clause is an object with a string \`sec\``, { clause: k });
    const ops = ['create', 'strike', 'repeal'].filter(o => o in c);
    const at = { clause: k, sec };
    if (ops.length !== 1) throw new Refused('format', `clause ${sec}: a clause has exactly one of \`create\`, \`strike\`, \`repeal\``, at);
    const op = ops[0];
    if (op === 'create') {
      const name = c.create;
      if (!isStr(name) || !NAME.test(name) || !['id', 'title', 'text'].every(f => isStr(c[f])) || c.text === '')
        throw new Refused('format', `clause ${sec}: \`create\` needs a name (a-z, 0-9, _) and the strings \`id\`, \`title\`, \`text\``, at);
      if (state.has(name)) throw new Refused('exists', `clause ${sec}: provision ${name} already exists`, { ...at, prov: name });
      const t = B(c.text);
      state.set(name, t); created.push(name); touch(name);
      steps.push({ sec, prov: name, op: 'create', at: null, removed: 0, added: t.length });
      return;
    }
    const name = op === 'strike' ? c.in : c.repeal;
    if (!isStr(name) || (op === 'strike' && !isStr(c.strike)) || ('within' in c && !isStr(c.within)))
      throw new Refused('format', `clause ${sec}: \`in\`, \`strike\`, \`within\` and \`repeal\` are strings`, at);
    const t = state.get(name) ?? null;
    if (t === null) throw new Refused('no-provision', `clause ${sec}: there is no provision ${name} on that day`, { ...at, prov: name });
    if (op === 'repeal') {
      state.set(name, null); touch(name);
      steps.push({ sec, prov: name, op: 'repeal', at: null, removed: t.length, added: 0 });
      return;
    }
    const q = B(c.strike);
    let lo = 0;
    if ('within' in c) {
      const w = B(c.within), ws = occurrences(t, w);
      if (ws.length === 0) throw new Refused('within-no-words', `clause ${sec}: provision ${name} has no such words. Nearest: “${nearest(t, w)}”`, { ...at, prov: name, count: 0, nearest: nearest(t, w) });
      if (ws.length > 1) throw new Refused('within-ambiguous', `clause ${sec}: these words are in provision ${name} ${ws.length} times`, { ...at, prov: name, count: ws.length });
      lo = ws[0];
    }
    const xs = occurrences(t, q, lo);
    if (xs.length === 0) throw new Refused('no-words', `clause ${sec}: provision ${name} has no such words. Nearest: “${nearest(t, q)}”`, { ...at, prov: name, count: 0, nearest: nearest(t, q) });
    if (xs.length > 1 && !('within' in c)) throw new Refused('ambiguous', `clause ${sec}: these words are in provision ${name} ${xs.length} times. Say which with \`within\``, { ...at, prov: name, count: xs.length });
    state.set(name, cut(t, xs[0], xs[0] + q.length)); touch(name);
    steps.push({ sec, prov: name, op: 'strike', at: xs[0], removed: q.length, added: 0 });
  });
  return { state, changed, steps, created };
}

// ---- charter ----
const speaks = (state, p, w) => { const t = state.get(p) ?? null; return t !== null && t.indexOf(B(w)) >= 0; };
function evaluate(e, state) {
  const [op, x] = Object.entries(e)[0];
  if (op === 'speaks') return speaks(state, x[0], x[1]);
  if (op === 'exists') return (state.get(x) ?? null) !== null;
  if (op === 'not') return !evaluate(x, state);
  if (op === 'and') return x.every(y => evaluate(y, state));
  if (op === 'or') return x.some(y => evaluate(y, state));
  throw new Error('unknown expression ' + op);
}
const charter = read('data/charter.json');
const falling = state => charter.tests.filter(t => !evaluate(t.expr, state)).map(t => t.name);

// ---- lint ----
const ONES = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth'];
const TEENS = ['tenth', 'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth'];
const ORDINALS = {};
ONES.forEach((w, i) => { ORDINALS[w] = i + 1; });
TEENS.forEach((w, i) => { ORDINALS[w] = i + 10; });
for (const [n, w, th] of [[20, 'twenty', 'twentieth'], [30, 'thirty', 'thirtieth']]) {
  ORDINALS[th] = n;
  ONES.forEach((o, i) => { ORDINALS[`${w}-${o}`] = n + i + 1; });
}
const ORD = '(?:' + Object.keys(ORDINALS).sort((a, b) => b.length - a.length || (a < b ? -1 : a > b ? 1 : 0)).join('|') + ')';
const ROMAN = { I: 1, II: 2, III: 3, IV: 4, V: 5, VI: 6, VII: 7 };
const PATTERNS = [
  ['amendment', `\\bthe (${ORD}) article of amendment\\b`, 'gi'],
  ['amendment', `\\bthe (${ORD}) amendment\\b`, 'gi'],
  ['section-of-article', `\\b(?:the (${ORD}(?:(?:, | and |, and )${ORD})*) Clauses? (?:in|of) )?the (${ORD}) Section of the (${ORD}) Article\\b`, 'gi'],
  ['section', '\\bSections? ([0-9]+(?:(?:, | and | or |, and |, or )[0-9]+)*)\\b(?: of this article\\b)?', 'gi'],
  ['article', '\\b[Aa]rticle (I|II|III|IV|V|VI|VII)\\b(?: of this Constitution\\b)?', 'g'],
  ['self', '\\bthis (?:article|amendment)\\b', 'gi'],
];
const TAIL = ' to the Constitution of the United States';
const ord = w => ORDINALS[w.toLowerCase()];
const paragraphs = s => s.split('\n').filter(p => p !== '');
function findRefs(name, text, state) {
  const found = [];
  const live = n => (state.get(n) ?? null) !== null;
  const entry = (m, target, ok, why) => {
    let rest = text.slice(m.index + m[0].length);
    if (rest.startsWith(TAIL)) rest = rest.slice(TAIL.length);
    found.push({ in: name, ref: m[0], target, ok, why, repeals: rest.startsWith(' is hereby repealed') });
  };
  const provision = (m, target) => {
    if (!state.has(target)) entry(m, target, false, 'no such provision');
    else if (!live(target)) entry(m, target, false, 'not in force');
    else return true;
    return false;
  };
  const ms = [];
  PATTERNS.forEach(([kind, src, flags], order) => { for (const m of text.matchAll(new RegExp(src, flags))) ms.push([m.index, order, kind, m]); });
  ms.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  for (const [start, , kind, m] of ms) {
    if (kind === 'amendment') {
      const target = `am${ord(m[1])}`;
      if (provision(m, target)) entry(m, target, true, '');
    } else if (kind === 'section-of-article') {
      const target = `a${ord(m[3])}_s${ord(m[2])}`;
      if (!provision(m, target)) continue;
      if (m[1] === undefined) { entry(m, target, true, ''); continue; }
      const count = paragraphs(state.get(target).toString('utf8')).length;
      for (const w of m[1].match(new RegExp(ORD, 'gi'))) { const n = ord(w); entry(m, `${target} clause ${n}`, n <= count, n <= count ? '' : 'no such clause'); }
    } else if (kind === 'section') {
      if (start === 0 || text[start - 1] === '\n') continue;
      for (const d of m[1].match(/[0-9]+/g)) {
        const n = parseInt(d, 10), am = /^(a[0-9]+)_s[0-9]+$/.exec(name);
        if (am) { const target = `${am[1]}_s${n}`; if (provision(m, target)) entry(m, target, true, ''); }
        else { const ok = paragraphs(text).some(p => p.startsWith(`Section ${n}.`)); entry(m, `${name} Section ${n}`, ok, ok ? '' : 'no such section'); }
      }
    } else if (kind === 'article') {
      const n = ROMAN[m[1]];
      const names = [...state.keys()].filter(x => x === `a${n}` || x.startsWith(`a${n}_s`));
      const ok = names.some(live);
      entry(m, `Article ${m[1]}`, ok, ok ? '' : names.length ? 'not in force' : 'no such provision');
    } else entry(m, name, true, '');
  }
  return found;
}
function lintRefs(state) {
  const out = [];
  for (const [name, t] of state) if (t !== null) out.push(...findRefs(name, t.toString('utf8'), state));
  return out;
}
const HOUSE = 435, SENATE = 100, STATES = 50;
const EQUAL = [['a5', 'no State, without its Consent, shall be deprived of its equal Suffrage in the Senate'], ['a1_s3', 'two Senators from each State'],
  ['a1_s3', 'each Senator shall have one Vote'], ['am17', 'two Senators from each State'], ['am17', 'each Senator shall have one vote']];
const SENATE_WORDS = ['Senate', 'Senator', 'representation in the Congress'];
const least = (f, n) => { for (let y = 0; y <= n; y++) if (f(y, n)) return y; };
function lint(before, after, created) {
  const key = r => JSON.stringify([r.in, r.ref, r.target]);
  const old = new Set(lintRefs(before).filter(r => !r.ok).map(key));
  const refs = lintRefs(after);
  const lost = EQUAL.filter(([p, w]) => speaks(before, p, w) && !speaks(after, p, w)).map(([p, w]) => ({ prov: p, words: w }));
  const text = created.filter(n => after.get(n) !== null).map(n => after.get(n).toString('utf8')).join('');
  return {
    refs: refs.length,
    dangling: refs.filter(r => !r.ok).map(r => ({ in: r.in, ref: r.ref, target: r.target, why: r.why, repeals: r.repeals, new: !old.has(key(r)) })),
    article_v: { house: [least((y, n) => 2 * n <= 3 * y, HOUSE), HOUSE], senate: [least((y, n) => 2 * n <= 3 * y, SENATE), SENATE],
      states: [least((y, n) => 3 * n <= 4 * y, STATES), STATES], equal_suffrage: lost.length > 0, lost, senate_words: SENATE_WORDS.filter(w => text.includes(w)) },
  };
}
function outcome(bill) {
  let r;
  try { r = applyBill(bill); } catch (e) { if (e instanceof Refused) return { accepted: false, error: e.info }; throw e; }
  return { accepted: true, changed: r.changed.map(n => ({ prov: n, sha256: sha(r.state.get(n)) })), steps: r.steps,
    fall: falling(r.state), lint: lint(stateOn(bill.day), r.state, r.created) };
}

// ---- compare ----
const expected = read('data/expected.json');
let failed = false;
const check = (ok, label) => { failed ||= !ok; console.log(`   ${ok ? 'OK  ' : 'FAIL'} ${label}`); };
const today = stateOn(charter.today);
console.log('SECOND ENGINE (Node) against data/expected.json');
check(expected.format === 1 && expected.today === charter.today, 'format 1, the same `today` as data/charter.json');
check(isDeepStrictEqual(expected.constitution, [...today].map(([n, t]) => ({ prov: n, sha256: sha(t) }))), `operative text today: ${today.size} provisions, the same sha256 for each`);
check(isDeepStrictEqual(expected.charter, { tests: charter.tests.length, fall_today: falling(today) }), `charter: ${charter.tests.length} tests, ${falling(today).length} do not hold today`);
const refs = lintRefs(today);
check(isDeepStrictEqual(expected.lint_today, { refs: refs.length, dangling: refs.filter(r => !r.ok).map(({ ok, ...r }) => r) }), `lint today: ${refs.length} references, ${refs.filter(r => !r.ok).length} dangling`);
const files = readdirSync(join(ROOT, 'data/bills')).filter(f => f.endsWith('.json'));
check(files.length === expected.bills.length, `${files.length} files in data/bills, ${expected.bills.length} bills in data/expected.json`);
let same = 0;
for (const b of expected.bills) {
  const ok = isDeepStrictEqual(outcome(read(b.file)), b.outcome);
  same += ok;
  if (!ok) check(false, `bill ${b.name}: the outcome is different`);
}
check(same === expected.bills.length, `${same} of ${expected.bills.length} bills: the same outcome`);
same = 0;
for (const v of expected.variants) {
  const ok = isDeepStrictEqual(outcome(v.bill), v.outcome);
  same += ok;
  if (!ok) check(false, `variant ${v.name}: the outcome is different`);
}
const refused = expected.variants.filter(v => !v.outcome.accepted).length;
check(same === expected.variants.length, `${same} of ${expected.variants.length} variants (${refused} refused, ${expected.variants.length - refused} accepted): the same outcome`);
console.log('\nRESULT: ' + (failed ? 'FAIL' : 'all checks passed'));
process.exit(failed ? 1 : 0);
