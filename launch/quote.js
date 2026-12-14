// The quote checker of the launch page. launch/build.py puts this file into the page; tools/quote_selftest.mjs tests it.
// Q is the data of quote_data() in launch/build.py: each provision as printed, with the day each word stops operating.
// Words are the runs of [A-Za-z0-9'-], exactly as launch/build.py splits them (the word count is checked). For the
// match, a word is then split at its hyphens ("two-thirds" = "two thirds"), case is ignored, a curly apostrophe is an
// apostrophe, and a number from 0 to 99 is also tried in words ("25 Years" = "twenty five Years").
// Answers: exact (every place, each with its state in our supersession map), close (the closest wording and the words
// that differ), known (a famous phrase from another document), or none.
const QUOTE = (() => {
  const TOK = /[A-Za-z0-9'\-]+/g;
  const pieces = (s, a) => {   // the hyphen-free pieces of one token, with their offsets in the text
    const out = [];
    for (const m of s.matchAll(/[^-]+/g)) out.push({ w: m[0].toLowerCase(), a: a + m.index, z: a + m.index + m[0].length });
    return out;
  };
  const words = s => [...s.matchAll(TOK)].flatMap(m => pieces(m[0], m.index)).map(x => x.w);
  const ONE = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve',
    'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
  const TEN = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
  const spell = n => n < 20 ? ONE[n] : TEN[Math.floor(n / 10)] + (n % 10 ? ' ' + ONE[n % 10] : '');
  const query = s => s.replace(/[‘’ʼ]/g, "'").replace(/[‐‑]/g, '-');
  const spelled = s => s.replace(/\b([0-9]{1,2})\b/g, (_, d) => spell(+d));
  // Famous words that people place in the Constitution. A query matches only if it is the phrase (or a part of it of
  // four words or more), not a longer text that contains it.
  const KNOWN = [
    ['all men are created equal', 'These words are from the Declaration of Independence (1776), not the Constitution.'],
    ['life liberty and the pursuit of happiness', 'These words are from the Declaration of Independence (1776). The Constitution has “life, liberty, or property” in the Fifth and Fourteenth Amendments.'],
    ['separation of church and state', 'The phrase is linked to a letter of Thomas Jefferson to the Danbury Baptists (1802), which speaks of “a wall of separation between Church & State”.'],
    ['government of the people by the people for the people', 'These words are from the Gettysburg Address of Abraham Lincoln (1863).'],
  ];
  let prepared = null;
  function prepare(Q) {
    if (prepared && prepared.Q === Q) return prepared;
    const P = Q.p.map(p => {
      const toks = [...p.s.matchAll(TOK)];
      if (toks.length !== p.c) throw new Error(p.n + ': the word count differs from launch/build.py');
      const runs = [];
      for (const [k, d, b, o] of p.r) for (let i = 0; i < k; i++) runs.push([d, b, o]);
      if (runs.length !== toks.length) throw new Error(p.n + ': the runs do not cover the words');
      const tok = [], dies = [], by = [], op = [], wordOf = [];
      toks.forEach((m, k) => pieces(m[0], m.index).forEach(x => { tok.push(x); dies.push(runs[k][0]); by.push(runs[k][1]); op.push(runs[k][2]); wordOf.push(k); }));
      return { ...p, tok, words: tok.map(x => x.w), dies, by, op, wordOf };
    });
    prepared = { Q, P };
    return prepared;
  }
  // The state of pieces i..j-1 of provision p on Q.today, in our supersession map.
  function status(Q, p, i, j) {
    const cut = [];
    for (let k = i; k < j; k++) if (p.dies[k] <= Q.today) cut.push(k);
    const wi = p.wordOf[i], wj = p.wordOf[j - 1] + 1;
    const notes = p.m.filter(([w, n]) => w < wj && w + n > wi).map(([, , day, kind, by]) => ({ day, kind, by }));
    const causes = [...new Map(cut.map(k => [p.by[k] + ':' + p.op[k], { by: p.by[k], op: p.op[k], day: p.dies[k] }])).values()];
    // How much of the query each kind of note covers, in words of the text.
    const cover = kind => {
      let n = 0;
      for (let w = wi; w < wj; w++) if (p.m.some(([a, k, day, kd]) => kd === kind && (kind !== 'expired' || day <= Q.today) && w >= a && w < a + k)) n++;
      return n === 0 ? 0 : n === wj - wi ? 2 : 1;   // 0 none, 1 part, 2 all
    };
    const ex = cover('expired'), md = cover('modified');
    const state = cut.length === j - i ? 'not in force' : cut.length ? 'partly in force'
      : ex === 2 ? 'expired' : ex === 1 ? 'partly expired' : md === 2 ? 'modified' : md === 1 ? 'partly modified' : 'in force';
    return { state, causes, notes, ex, md };
  }
  function hit(Q, p, i, j) {
    return { name: p.n, title: p.t, day: p.d, i, j, from: p.tok[i].a, to: p.tok[j - 1].z, text: p.s, ...status(Q, p, i, j) };
  }
  function exactAll(Q, P, q) {
    const out = [];
    for (const p of P) {
      const W = p.words;
      for (let i = 0; i + q.length <= W.length; i++) {
        let k = 0;
        while (k < q.length && W[i + k] === q[k]) k++;
        if (k === q.length) out.push(hit(Q, p, i, i + q.length));
      }
    }
    return out;
  }
  // Approximate substring match on words (free start and end in the text); returns [distance, start, end, ops].
  function closest(q, W) {
    const n = q.length, m = W.length;
    const D = Array.from({ length: n + 1 }, () => new Int32Array(m + 1));
    for (let i = 1; i <= n; i++) {
      D[i][0] = i;
      for (let j = 1; j <= m; j++) {
        const s = D[i - 1][j - 1] + (q[i - 1] === W[j - 1] ? 0 : 1);
        D[i][j] = Math.min(s, D[i - 1][j] + 1, D[i][j - 1] + 1);
      }
    }
    // On a tie, extend a match that continues into the next word (so 'religions' is read as 'religion', changed).
    let end = 0;
    for (let j = 1; j <= m; j++) if (D[n][j] < D[n][end] || (D[n][j] === D[n][end] && j === end + 1 && end > 0)) end = j;
    const ops = [];
    let i = n, j = end;
    while (i > 0) {
      if (j > 0 && D[i][j] === D[i - 1][j - 1] + (q[i - 1] === W[j - 1] ? 0 : 1)) { ops.push(q[i - 1] === W[j - 1] ? ['=', j - 1] : ['~', j - 1, q[i - 1]]); i--; j--; }
      else if (D[i][j] === D[i - 1][j] + 1) { ops.push(['-', null, q[i - 1]]); i--; }
      else { ops.push(['+', j - 1]); j--; }
    }
    return [D[n][end], j, end, ops.reverse()];
  }
  function check(Q, input) {
    const { P } = prepare(Q);
    const raw = query(input);
    const tries = [...new Set([raw, spelled(raw)])].map(words);
    const q0 = tries[0];
    if (q0.length < 2 && tries.every(q => q.length < 2)) return { kind: 'short', words: q0.length };
    if (q0.length > 80) return { kind: 'long', words: q0.length };
    for (const q of tries) {
      if (q.length < 2) continue;
      const hits = exactAll(Q, P, q);
      if (hits.length) return { kind: 'exact', hits, words: q.length, spelled: q !== q0 };
    }
    const qs = ' ' + q0.join(' ') + ' ';
    const known = KNOWN.find(([k]) => qs === ' ' + k + ' ' || (q0.length >= 4 && (' ' + k + ' ').includes(qs)));
    if (known) return { kind: 'known', note: known[1], words: q0.length };
    let best = null;
    for (const q of tries) {
      if (q.length < 3) continue;
      for (const p of P) {
        const [d, a, z, ops] = closest(q, p.words);
        if (z > a && d <= Math.max(1, Math.floor(q.length / 3)) && d < q.length && (!best || d < best.d)) best = { d, p, a, z, ops };
      }
    }
    if (best) {
      const p = best.p, w = k => p.s.slice(p.tok[k].a, p.tok[k].z);
      return { kind: 'close', words: q0.length, hit: { ...hit(Q, p, best.a, best.z), distance: best.d,
        differ: best.ops.filter(o => o[0] !== '=').map(o => ({ op: o[0], word: o[1] === null ? null : w(o[1]), yours: o[2] ?? null })) } };
    }
    return { kind: 'none', words: q0.length };
  }
  const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const dname = n => `${n % 100} ${MON[Math.floor(n / 100) % 100 - 1]} ${Math.floor(n / 10000)}`;
  const ordn = k => { const t = ['th', 'st', 'nd', 'rd'], v = k % 100; return k + (t[(v - 20) % 10] || t[v] || t[0]); };
  const by = c => `the ${ordn(c.by)} Amendment, effective ${dname(c.day)}`;
  // One sentence on the state of a hit. ok = still operative in some form.
  function stateLine(h) {
    const c = h.causes.map(x => (x.op === 'omit' ? 'repealed by ' : 'replaced by ') + by(x)).join('; ');
    const ex = h.notes.find(x => x.kind === 'expired');
    const mds = [...new Map(h.notes.filter(x => x.kind === 'modified').map(x => [x.by, x])).values()];
    const parts = [];
    if (h.ex) parts.push(`${h.ex === 2 ? 'these words' : 'some of these words'} ended by their own terms on ${dname(ex.day)}`);
    if (h.md) parts.push(`${mds.map(by).join(' and ')}, ${mds.length > 1 ? 'change' : 'changes'} how ${h.md === 2 ? 'these' : 'some of these'} words work`);
    const also = parts.length ? ' Also, ' + parts.join(', and ') + '.' : '';
    if (h.state === 'not in force') return [false, `No longer operative: ${c}.` + also];
    if (h.state === 'partly in force') return [false, `Partly operative: some of these words were ${c}.` + also];
    if (!parts.length) return [true, 'Still operative: no later amendment replaced these words.'];
    if (h.ex === 2 && !h.md) return [false, `Still in the text, but these words ended by their own terms on ${dname(ex.day)}.`];
    return [h.ex !== 2, 'Still in the text; ' + parts.join(', and ') + '.'];
  }
  // The text of the answer, for the page to render: { verdict, ok, items: [{ title, line, hit }], more, notes: [] }.
  function explain(r) {
    if (r.kind === 'short') return { verdict: null, notes: ['Enter at least two words.'] };
    if (r.kind === 'long') return { verdict: null, notes: ['Enter 80 words or fewer.'] };
    const searched = 'We searched the Constitution as ratified, with all 27 amendments, including the words that no longer operate.';
    const map = '“Operative” is under our map of which words later amendments replaced: a reading, not a court decision.';
    if (r.kind === 'exact') {
      const H = r.hits, places = [...new Set(H.map(h => h.title))];
      const verdict = (H.length === 1 ? `This wording appears in ${H[0].title}.` : `This wording appears ${H.length} times, in ${places.length === 1 ? places[0] : places.length + ' provisions'}.`)
        + (r.spelled ? ' (With the number in words, as the text writes it.)' : '');
      const items = H.map(h => ({ title: h.title, line: stateLine(h)[1], hit: h }));
      return { verdict, ok: H.every(h => stateLine(h)[0]), items: items.slice(0, 4), more: items.slice(4), notes: [map] };
    }
    if (r.kind === 'close') {
      const h = r.hit;
      const dif = h.differ.map(d => d.op === '~' ? `the text has “${d.word}” where you have “${d.yours}”` : d.op === '+' ? `the text has “${d.word}”, which you leave out` : `you add “${d.yours}”`);
      return { verdict: `Not found as written. The closest wording is in ${h.title}:`, ok: false, items: [{ title: h.title, line: null, hit: h }], more: [],
        notes: [`${h.distance} ${h.distance === 1 ? 'difference' : 'differences'}: ${dif.join('; ')}.`, `About the closest wording: ${stateLine(h)[1]}`, map] };
    }
    if (r.kind === 'known') return { verdict: 'Not found in the text of the Constitution.', ok: false, items: [], more: [], notes: [r.note, searched] };
    return { verdict: 'Not found in the text of the Constitution, and no close wording.', ok: false, items: [], more: [],
      notes: [searched + ' Case, punctuation and hyphens do not matter; the spelling of 1787 does: the text has “chuse” and “Defence”.'] };
  }
  // The address of the explorer's reader for a date input value (YYYY-MM-DD), or for no date.
  const readHref = (base, v) => base + '#read' + (/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(v || '') ? '@' + v.replace(/-/g, '') : '');
  return { check, words, explain, readHref, dname };
})();
if (typeof module !== 'undefined') module.exports = QUOTE;
