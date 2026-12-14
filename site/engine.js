// site/engine.js — the second engine (JavaScript) for the US Constitution project.
//
// One ES module, no imports. It runs in a browser (inlined in site/index.html) and
// in Node (tools/agree.mjs). Specification: docs/formats.md. Reference: tools/check.py
// (build, run_edits) and tools/bills.py.
//
// All text is UTF-8 bytes (Uint8Array). All positions are byte offsets.
//
//   const E = makeEngine({ provisions, supersession, charter });
//   E.textOn('a1_s3', 19130408)      -> Uint8Array | null   (operative text on a day)
//   E.blame('a1_s3', 19130408)       -> who wrote each run of bytes, and what superseded it
//   E.outcome(bill)                  -> the outcome object of docs/formats.md, section 5
//   E.report(bill)                   -> outcome + before/after of each changed provision
//   E.falling(state), E.lintToday(day), E.spanStatus(name, day, pos, len)

const ENC = new TextEncoder();
const DEC = new TextDecoder('utf-8');
const DEC_STRICT = new TextDecoder('utf-8', { fatal: true });

export const toBytes = s => ENC.encode(s);
export const toText = b => DEC.decode(b);

// ---------- bytes ----------

export function indexOf(t, q, lo = 0) {
  const n = t.length, m = q.length;
  if (m === 0) return lo <= n ? lo : -1;
  const q0 = q[0];
  outer: for (let i = Math.max(0, lo); i + m <= n; i++) {
    if (t[i] !== q0) continue;
    for (let k = 1; k < m; k++) if (t[i + k] !== q[k]) continue outer;
    return i;
  }
  return -1;
}

function cut(t, i, j) {
  const out = new Uint8Array(t.length - (j - i));
  out.set(t.subarray(0, i), 0);
  out.set(t.subarray(j), i);
  return out;
}

function sameBytes(a, b) {
  if (a === null || b === null) return a === b;
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
  return true;
}

// docs/formats.md, "Words"
export function occurrences(t, q, lo = 0) {
  const out = [];
  if (q.length === 0) return out;
  for (let i = indexOf(t, q, lo); i >= 0; i = indexOf(t, q, i + 1)) out.push(i);
  return out;
}

export function bytesBetween(t, i, j) {
  try { return DEC_STRICT.decode(t.subarray(i, j)); } catch { return ''; }
}

export function nearest(t, q) {
  let bk = 0, bi = 0;
  for (let i = 0; i < t.length; i++) {
    let k = 0;
    while (k < q.length && i + k < t.length && t[i + k] === q[k]) k++;
    if (k > bk) { bk = k; bi = i; }
  }
  return bytesBetween(t, bi, Math.min(t.length, bi + bk + 50));
}

// ---------- sha256 (FIPS 180-4), so that the browser needs no async crypto ----------

const K256 = new Uint32Array([
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]);

export function sha256(b) {
  if (b === null) return null;
  const n = b.length, total = ((n + 9 + 63) >> 6) << 6;
  const m = new Uint8Array(total);
  m.set(b); m[n] = 0x80;
  const dv = new DataView(m.buffer);
  dv.setUint32(total - 8, Math.floor(n / 0x20000000));
  dv.setUint32(total - 4, (n << 3) >>> 0);
  const h = new Uint32Array([0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]);
  const w = new Uint32Array(64);
  const r = (x, k) => (x >>> k) | (x << (32 - k));
  for (let o = 0; o < total; o += 64) {
    for (let i = 0; i < 16; i++) w[i] = dv.getUint32(o + 4 * i);
    for (let i = 16; i < 64; i++) {
      const a = w[i - 15], c = w[i - 2];
      w[i] = (w[i - 16] + (r(a, 7) ^ r(a, 18) ^ (a >>> 3)) + w[i - 7] + (r(c, 17) ^ r(c, 19) ^ (c >>> 10))) >>> 0;
    }
    let [a, bb, c, d, e, f, g, hh] = h;
    for (let i = 0; i < 64; i++) {
      const t1 = (hh + (r(e, 6) ^ r(e, 11) ^ r(e, 25)) + ((e & f) ^ (~e & g)) + K256[i] + w[i]) >>> 0;
      const t2 = ((r(a, 2) ^ r(a, 13) ^ r(a, 22)) + ((a & bb) ^ (a & c) ^ (bb & c))) >>> 0;
      hh = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = bb; bb = a; a = (t1 + t2) >>> 0;
    }
    h[0] += a; h[1] += bb; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += hh;
  }
  let s = '';
  for (const x of h) s += x.toString(16).padStart(8, '0');
  return s;
}

// ---------- segments: which bytes of an older text are still there ----------
// A list of [start, end) ranges of the older text, in order. The bytes of the current
// text are these ranges joined.

function cutSegs(segs, i, j) {
  const kept = [], removed = [];
  let at = 0;
  for (const [s, e] of segs) {
    const len = e - s, a = Math.max(i, at), b = Math.min(j, at + len);
    if (a < b) {
      if (a > at) kept.push([s, s + (a - at)]);
      removed.push([s + (a - at), s + (b - at)]);
      if (b < at + len) kept.push([s + (b - at), e]);
    } else kept.push([s, e]);
    at += len;
  }
  return { kept, removed };
}

function mapSegs(segs, i, j) { return cutSegs(segs, i, j).removed; }

// ---------- refusals ----------

export class Refused extends Error {
  constructor(kind, message, x = {}) {
    super(message);
    this.info = { kind, clause: x.clause ?? null, sec: x.sec ?? null, prov: x.prov ?? null,
      count: x.count ?? null, nearest: x.nearest ?? null, message };
  }
}

// ---------- lint tables (docs/formats.md, section 4) ----------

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

export const HOUSE = 435, SENATE = 100, STATES = 50;
const EQUAL = [
  ['a5', 'no State, without its Consent, shall be deprived of its equal Suffrage in the Senate'],
  ['a1_s3', 'two Senators from each State'],
  ['a1_s3', 'each Senator shall have one Vote'],
  ['am17', 'two Senators from each State'],
  ['am17', 'each Senator shall have one vote']];
const SENATE_WORDS = ['Senate', 'Senator', 'representation in the Congress'];
const least = (f, n) => { for (let y = 0; y <= n; y++) if (f(y, n)) return y; };
const twoThirds = (y, n) => 2 * n <= 3 * y;
const threeFourths = (y, n) => 3 * n <= 4 * y;
export function articleVNumbers() {
  return { house: [least(twoThirds, HOUSE), HOUSE], senate: [least(twoThirds, SENATE), SENATE], states: [least(threeFourths, STATES), STATES] };
}

const NAME = /^[a-z][a-z0-9_]*$/;
const isStr = x => typeof x === 'string';
const live = (state, n) => (state.get(n) ?? null) !== null;

export function speaks(state, p, w) {
  const t = state.get(p) ?? null;
  return t !== null && indexOf(t, toBytes(w)) >= 0;
}

export function evaluate(e, state) {
  const keys = e !== null && typeof e === 'object' && !Array.isArray(e) ? Object.keys(e) : [];
  if (keys.length !== 1) throw new Error('an expression is an object with one key');
  const op = keys[0], x = e[op];
  if (op === 'speaks') return speaks(state, x[0], x[1]);
  if (op === 'exists') return live(state, x);
  if (op === 'not') return !evaluate(x, state);
  if (op === 'and') return x.every(y => evaluate(y, state));
  if (op === 'or') return x.some(y => evaluate(y, state));
  throw new Error('unknown expression ' + op);
}

// every {prov, words} quotation of an expression, with `neg` = below an odd number of `not`
export function quotations(e, neg = false, out = []) {
  const op = Object.keys(e)[0], x = e[op];
  if (op === 'speaks') out.push({ prov: x[0], words: x[1], neg });
  else if (op === 'exists') out.push({ prov: x, words: null, neg });
  else if (op === 'not') quotations(x, !neg, out);
  else for (const y of x) quotations(y, neg, out);
  return out;
}

function findRefs(name, text, state) {
  const found = [];
  const entry = (m, target, ok, why) => {
    let rest = text.slice(m.index + m[0].length);
    if (rest.startsWith(TAIL)) rest = rest.slice(TAIL.length);
    found.push({ in: name, ref: m[0], target, ok, why, repeals: rest.startsWith(' is hereby repealed') });
  };
  const provision = (m, target) => {
    if (!state.has(target)) entry(m, target, false, 'no such provision');
    else if (!live(state, target)) entry(m, target, false, 'not in force');
    else return true;
    return false;
  };
  const ms = [];
  PATTERNS.forEach(([kind, src, flags], order) => {
    for (const m of text.matchAll(new RegExp(src, flags))) ms.push([m.index, order, kind, m]);
  });
  ms.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  for (const [start, , kind, m] of ms) {
    if (kind === 'amendment') {
      const target = `am${ord(m[1])}`;
      if (provision(m, target)) entry(m, target, true, '');
    } else if (kind === 'section-of-article') {
      const target = `a${ord(m[3])}_s${ord(m[2])}`;
      if (!provision(m, target)) continue;
      if (m[1] === undefined) { entry(m, target, true, ''); continue; }
      const count = paragraphs(toText(state.get(target))).length;
      for (const w of m[1].match(new RegExp(ORD, 'gi'))) {
        const n = ord(w);
        entry(m, `${target} clause ${n}`, n <= count, n <= count ? '' : 'no such clause');
      }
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
      const ok = names.some(x => live(state, x));
      entry(m, `Article ${m[1]}`, ok, ok ? '' : names.length ? 'not in force' : 'no such provision');
    } else entry(m, name, true, '');
  }
  return found;
}

// all references of a state, each {in, ref, target, ok, why, repeals}
export function lintRefs(state) {
  const out = [];
  for (const [name, t] of state) if (t !== null) out.push(...findRefs(name, toText(t), state));
  return out;
}

// ---------- the engine ----------

export function makeEngine({ provisions, supersession, charter }) {
  const prov = provisions.provisions ?? provisions;
  const tests = charter ? charter.tests : [];

  // 1. the history of each provision (docs/formats.md, section 1)
  const H = new Map();
  const amendDay = {};
  for (const p of prov) if (/^am[0-9]+$/.test(p.name)) amendDay[+p.name.slice(2)] = p.day;
  {
    const now = new Map(), segs = new Map();
    for (const p of prov) {
      const b = toBytes(p.text);
      const by = /^am[0-9]+$/.test(p.name) ? +p.name.slice(2) : 0;
      H.set(p.name, { name: p.name, id: p.id, title: p.title, day: p.day, by, printed: b, notes: [],
        edits: [{ op: 'create', day: p.day, by, sec: '' }] });
      now.set(p.name, b); segs.set(p.name, [[0, b.length]]);
    }
    // The effective day of an entry: its own `day` if it has one (an amendment can delay
    // its effect, and an `expired` entry has no amendment), else the day of Amendment `by`.
    const entries = supersession.entries.map((e, k) => [Number.isInteger(e.day) ? e.day : amendDay[e.by], k, e]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    for (const [day, , e] of entries) {
      const by = e.by ?? null;
      const where = by === null ? `${e.in} (${e.kind})` : `${e.in} by Amendment ${e.by}`;
      const h = H.get(e.in), t = now.get(e.in) ?? null;
      if (day === undefined) throw new Error(`${where}: the entry has no day and no amendment that is in the text`);
      if (!h || t === null) throw new Error(`${where}: there is no such provision on that day`);
      if (day < h.day) throw new Error(`${where}: the amendment is older than the provision`);
      if (e.kind === 'repeal') {
        h.edits.push({ op: 'omit', day, by, sec: e.sec ?? '', why: e.why ?? '', removed: segs.get(e.in) });
        now.set(e.in, null); segs.set(e.in, []);
        continue;
      }
      const from = toBytes(e.from), through = toBytes(e.through);
      const n = occurrences(t, from).length;
      if (n !== 1) throw new Error(`${where}: the words ${JSON.stringify(e.from)} are in the text ${n} times (must be 1)`);
      const i = indexOf(t, from), j0 = indexOf(t, through, i);
      if (j0 < 0) throw new Error(`${where}: the end words ${JSON.stringify(e.through)} are not after the start words`);
      const j = j0 + through.length;
      if (e.kind !== 'strike') {
        // `modified`, `expired` (and any later kind that is not a strike or a repeal):
        // the words stay in the text; the entry is a dated note on them
        h.notes.push({ kind: e.kind, day, by, sec: e.sec ?? '', why: e.why ?? '', ranges: mapSegs(segs.get(e.in), i, j) });
        continue;
      }
      const c = cutSegs(segs.get(e.in), i, j);
      h.edits.push({ op: 'splice', day, by, sec: e.sec ?? '', why: e.why ?? '', pos: i, len: j - i, old: t.slice(i, j), removed: c.removed });
      now.set(e.in, cut(t, i, j)); segs.set(e.in, c.kept);
    }
  }
  const names = [...H.keys()];
  const lastEdit = Math.max(...[...H.values()].flatMap(h => h.edits.map(e => e.day)));
  const days = [...new Set([...H.values()].flatMap(h => h.edits.map(e => e.day)))].sort((a, b) => a - b);
  // days of notes only (the text does not change on them; the explorer has a stop for each)
  const noteDays = [...new Set([...H.values()].flatMap(h => h.notes.map(n => n.day)))].filter(d => !days.includes(d)).sort((a, b) => a - b);

  // the operative text on a day: replay of the edits on bytes (tools/check.py run_edits)
  function replay(edits, printed, day) {
    let t = null, last = 0;
    for (const e of edits) {
      if (e.day > day) continue;
      if (e.day < last) throw new Error('edits are not in date order');
      last = e.day;
      if (e.op === 'create') {
        if (t !== null) throw new Error('create: the provision is already there');
        t = printed;
      } else if (e.op === 'omit') {
        if (t === null) throw new Error('omit: there is no provision');
        t = null;
      } else {
        if (t === null || !sameBytes(t.subarray(e.pos, e.pos + e.len), e.old)) throw new Error(`the old words are not at position ${e.pos}`);
        t = cut(t, e.pos, e.pos + e.len);
      }
    }
    return t;
  }
  function textOn(name, day) {
    const h = H.get(name);
    return h ? replay(h.edits, h.printed, day) : null;
  }
  function stateOn(day) {
    const s = new Map();
    for (const n of names) s.set(n, textOn(n, day));
    return s;
  }

  // blame: every byte of the text as ratified, in runs. This works on positions only
  // (it does not use `replay`), so tools/agree.mjs can compare the two.
  //   status: 'not-yet' | 'in-force' | 'repealed'
  //   source: {by, day}   by = 0 is the text of 1787, by = N is Amendment N
  //   runs:   [{start, end, live: true} | {start, end, live: false, kind: 'strike'|'repeal', by, sec, day, why}]
  //   notes:  [{start, end, kind, by, sec, day, why}]  words that stay: 'modified' (a later amendment
  //           changed their effect) or 'expired' (by: null; their time is past)
  function blame(name, day) {
    const h = H.get(name);
    if (!h) return null;
    const source = { by: h.by, day: h.day };
    if (day < h.day) return { status: 'not-yet', source, runs: [], notes: [] };
    const gone = [];
    let status = 'in-force';
    for (const e of h.edits) {
      if (e.day > day || e.op === 'create') continue;
      if (e.op === 'omit') status = 'repealed';
      for (const [s, en] of e.removed) gone.push({ start: s, end: en, live: false, kind: e.op === 'omit' ? 'repeal' : 'strike', by: e.by, sec: e.sec, day: e.day, why: e.why });
    }
    gone.sort((a, b) => a.start - b.start);
    const runs = [];
    let at = 0;
    for (const g of gone) {
      if (g.start > at) runs.push({ start: at, end: g.start, live: true });
      runs.push(g); at = g.end;
    }
    if (at < h.printed.length) runs.push({ start: at, end: h.printed.length, live: true });
    const notes = [];
    for (const n of h.notes) if (n.day <= day) for (const [s, en] of n.ranges) notes.push({ start: s, end: en, kind: n.kind, by: n.by, sec: n.sec, day: n.day, why: n.why });
    return { status, source, runs, notes };
  }

  // the runs in force, read from the text as ratified and joined
  function blameText(name, day) {
    const b = blame(name, day), h = H.get(name);
    if (!b || b.status !== 'in-force') return null;
    const parts = b.runs.filter(r => r.live);
    const out = new Uint8Array(parts.reduce((n, r) => n + r.end - r.start, 0));
    let at = 0;
    for (const r of parts) { out.set(h.printed.subarray(r.start, r.end), at); at += r.end - r.start; }
    return out;
  }

  // a span of the text as ratified on a day (tools/rules.py `status`)
  function spanStatus(name, day, pos, len) {
    const b = blame(name, day);
    if (!b || b.status === 'not-yet') return 'not yet';
    if (b.status === 'repealed') return 'repealed';
    let n = 0;
    for (const r of b.runs) if (r.live) n += Math.max(0, Math.min(r.end, pos + len) - Math.max(r.start, pos));
    return n === len ? 'in force' : n === 0 ? 'superseded' : 'partly superseded';
  }
  // the run that superseded a span (the first one), for display
  function spanCause(name, day, pos, len) {
    const b = blame(name, day);
    if (!b) return null;
    return b.runs.find(r => !r.live && r.start < pos + len && r.end > pos) ?? null;
  }

  // 3. bills (docs/formats.md, section 3)
  function applyBill(bill) {
    const isObj = x => x !== null && typeof x === 'object' && !Array.isArray(x);
    const day = isObj(bill) ? bill.day : undefined;
    if (!Number.isInteger(day)) throw new Refused('format', 'the bill has no day (a number yyyymmdd)');
    if (day < lastEdit) throw new Refused('day', `the bill's day ${day} is before the last edit of the Constitution (${lastEdit})`);
    if (!Array.isArray(bill.clauses) || bill.clauses.length === 0) throw new Refused('format', 'the bill has no clauses');
    const before = stateOn(day), state = new Map(before);
    const changed = [], steps = [], created = [], segs = new Map(), meta = new Map();
    const touch = n => { if (!changed.includes(n)) changed.push(n); };
    const segsOf = n => { if (!segs.has(n)) segs.set(n, [[0, before.get(n).length]]); return segs.get(n); };
    bill.clauses.forEach((c, k) => {
      const sec = isObj(c) ? c.sec : undefined;
      if (!isObj(c) || !isStr(sec)) throw new Refused('format', `clause number ${k + 1}: a clause is an object with a string \`sec\``, { clause: k });
      const ops = ['create', 'strike', 'repeal'].filter(o => Object.prototype.hasOwnProperty.call(c, o));
      const at = { clause: k, sec };
      if (ops.length !== 1) throw new Refused('format', `clause ${sec}: a clause has exactly one of \`create\`, \`strike\`, \`repeal\``, at);
      const op = ops[0];
      if (op === 'create') {
        const name = c.create;
        if (!isStr(name) || !NAME.test(name) || !['id', 'title', 'text'].every(f => isStr(c[f])) || c.text === '')
          throw new Refused('format', `clause ${sec}: \`create\` needs a name (a-z, 0-9, _) and the strings \`id\`, \`title\`, \`text\``, at);
        if (state.has(name)) throw new Refused('exists', `clause ${sec}: provision ${name} already exists`, { ...at, prov: name });
        const t = toBytes(c.text);
        state.set(name, t); created.push(name); touch(name);
        meta.set(name, { id: c.id, title: c.title });
        steps.push({ sec, prov: name, op: 'create', at: null, removed: 0, added: t.length });
        return;
      }
      const name = op === 'strike' ? c.in : c.repeal;
      const hasWithin = Object.prototype.hasOwnProperty.call(c, 'within');
      if (!isStr(name) || (op === 'strike' && !isStr(c.strike)) || (hasWithin && !isStr(c.within)))
        throw new Refused('format', `clause ${sec}: \`in\`, \`strike\`, \`within\` and \`repeal\` are strings`, at);
      const t = state.get(name) ?? null;
      if (t === null) throw new Refused('no-provision', `clause ${sec}: there is no provision ${name} on that day`, { ...at, prov: name });
      const mine = created.includes(name);
      if (op === 'repeal') {
        state.set(name, null); touch(name);
        if (!mine) segs.set(name, []);
        steps.push({ sec, prov: name, op: 'repeal', at: null, removed: t.length, added: 0 });
        return;
      }
      const q = toBytes(c.strike);
      let lo = 0;
      if (hasWithin) {
        const w = toBytes(c.within), ws = occurrences(t, w);
        if (ws.length === 0) { const nr = nearest(t, w); throw new Refused('within-no-words', `clause ${sec}: provision ${name} has no such words. Nearest: “${nr}”`, { ...at, prov: name, count: 0, nearest: nr }); }
        if (ws.length > 1) throw new Refused('within-ambiguous', `clause ${sec}: these words are in provision ${name} ${ws.length} times`, { ...at, prov: name, count: ws.length });
        lo = ws[0];
      }
      const xs = occurrences(t, q, lo);
      if (xs.length === 0) { const nr = nearest(t, q); throw new Refused('no-words', `clause ${sec}: provision ${name} has no such words. Nearest: “${nr}”`, { ...at, prov: name, count: 0, nearest: nr }); }
      if (xs.length > 1 && !hasWithin) throw new Refused('ambiguous', `clause ${sec}: these words are in provision ${name} ${xs.length} times. Say which with \`within\``, { ...at, prov: name, count: xs.length });
      state.set(name, cut(t, xs[0], xs[0] + q.length)); touch(name);
      if (!mine) segs.set(name, cutSegs(segsOf(name), xs[0], xs[0] + q.length).kept);
      steps.push({ sec, prov: name, op: 'strike', at: xs[0], removed: q.length, added: 0 });
    });
    return { day, before, state, changed, steps, created, segs, meta };
  }

  const falling = state => tests.filter(t => !evaluate(t.expr, state)).map(t => t.name);

  function lintState(state) {
    const refs = lintRefs(state);
    return { refs: refs.length, dangling: refs.filter(r => !r.ok).map(({ ok, ...r }) => r) };
  }
  const lintToday = day => lintState(stateOn(day));

  function lint(before, after, created) {
    const key = r => JSON.stringify([r.in, r.ref, r.target]);
    const old = new Set(lintRefs(before).filter(r => !r.ok).map(key));
    const refs = lintRefs(after);
    const lost = EQUAL.filter(([p, w]) => speaks(before, p, w) && !speaks(after, p, w)).map(([p, w]) => ({ prov: p, words: w }));
    const text = created.filter(n => after.get(n) !== null).map(n => toText(after.get(n))).join('');
    return {
      refs: refs.length,
      dangling: refs.filter(r => !r.ok).map(r => ({ in: r.in, ref: r.ref, target: r.target, why: r.why, repeals: r.repeals, new: !old.has(key(r)) })),
      article_v: { ...articleVNumbers(), equal_suffrage: lost.length > 0, lost, senate_words: SENATE_WORDS.filter(w => text.includes(w)) },
    };
  }

  function finish(r) {
    return { accepted: true, changed: r.changed.map(n => ({ prov: n, sha256: sha256(r.state.get(n)) })), steps: r.steps,
      fall: falling(r.state), lint: lint(r.before, r.state, r.created) };
  }

  // the outcome object of docs/formats.md, section 5
  function outcome(bill) {
    let r;
    try { r = applyBill(bill); } catch (e) { if (e instanceof Refused) return { accepted: false, error: e.info }; throw e; }
    return finish(r);
  }

  // outcome, and for each changed provision the text before and after:
  //   views: [{prov, id, created, before: bytes|null, after: bytes|null, runs: [{start, end, live}]}]
  // `runs` are ranges of `before` (for a created provision: of its new text).
  function report(bill) {
    let r;
    try { r = applyBill(bill); } catch (e) { if (e instanceof Refused) return { outcome: { accepted: false, error: e.info }, views: [] }; throw e; }
    const views = r.changed.map(n => {
      const made = r.created.includes(n);
      const base = made ? toBytes(bill.clauses.find(c => c.create === n).text) : r.before.get(n);
      const after = r.state.get(n);
      let keep = made ? (after === null ? [] : null) : r.segs.get(n);
      if (keep === null) {
        // a created provision that later clauses of the same bill struck words from
        keep = [[0, base.length]];
        for (const s of r.steps) if (s.prov === n && s.op === 'strike') keep = cutSegs(keep, s.at, s.at + s.removed).kept;
      }
      const runs = [];
      let at = 0;
      for (const [s, e] of keep) { if (s > at) runs.push({ start: at, end: s, live: false }); runs.push({ start: s, end: e, live: true }); at = e; }
      if (at < base.length) runs.push({ start: at, end: base.length, live: false });
      const h = H.get(n);
      return { prov: n, id: made ? r.meta.get(n).id : h.id, created: made, before: made ? null : base, base, after, runs };
    });
    return { outcome: finish(r), views, day: r.day };
  }

  return { H, names, days, noteDays, lastEdit, amendDay, tests, textOn, stateOn, blame, blameText, spanStatus, spanCause,
    applyBill, outcome, report, falling, lintState, lintToday, lint };
}
