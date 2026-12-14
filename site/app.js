// site/app.js — the page. site/build.py puts this after site/engine.js in ONE inline module,
// so the names of the engine (makeEngine, toBytes, toText, indexOf, articleVNumbers) are in scope.
// No network. No storage. All numbers come from the inlined data or from the engine.
{
const D = JSON.parse(document.getElementById('us-data').textContent);
const E = makeEngine(D);
const F = D.findings || {};
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const yearOf = d => Math.floor(d / 10000);
const fmtDay = d => (d >= 99990000 ? 'the end of the record' : `${d % 100} ${MONTHS[Math.floor(d / 100) % 100 - 1] ?? '?'} ${yearOf(d)}`);
const num = n => Number(n).toLocaleString('en-US');
const countWords = s => (s.match(/\S+/g) || []).length;
const TODAY = D.charter.today;
const idOf = n => (E.H.get(n) ? E.H.get(n).id : n);
const amId = by => (by === 0 ? 'the original text' : by === null || by === undefined ? 'no amendment' : idOf('am' + by));
const roman = n => idOf(n).replace(/^Amendment /, '');
const link = (name, day, label) => `<a href="#${esc(name)}${day === TODAY ? '' : '@' + day}">${esc(label ?? idOf(name))}</a>`;
const VIEWS = [['tour', 'Guided tour'], ['read', 'Read'], ['write', 'Write an amendment'], ['rules', 'Rules'], ['findings', 'Findings'], ['about', 'About']];
const S = { view: 'tour', day: TODAY, sup: false, blame: false, target: null, story: 0 };
const done = {};

// ---------- stops of the day control ----------
const STOPS = [...E.days, ...E.noteDays].sort((a, b) => a - b).map(day => {
  const made = E.names.filter(n => E.H.get(n).day === day);
  const ams = made.filter(n => E.H.get(n).by > 0);
  const hit = E.names.filter(n => E.H.get(n).edits.some(e => e.day === day && e.op !== 'create'));
  const noted = E.names.filter(n => E.H.get(n).notes.some(x => x.day === day));
  if (made.length === 0) return { day, label: String(yearOf(day)), sub: hit.length ? 'takes effect' : 'note', hit, noted,
    what: hit.length ? 'A change takes effect on this day (later than the ratification of its amendment)' : 'The words do not change on this day; a note starts' };
  const sub = ams.length === 0 ? 'Constitution' : ams.length === 1 ? roman(ams[0]) : `${roman(ams[0])}–${roman(ams[ams.length - 1])}`;
  const what = ams.length === 0 ? 'The Constitution comes into force' : ams.length === 1 ? `${idOf(ams[0])} ratified` : `Amendments ${roman(ams[0])} to ${roman(ams[ams.length - 1])} ratified`;
  return { day, label: String(yearOf(day)), sub, what, hit, noted };
});
if (TODAY > E.lastEdit) STOPS.push({ day: TODAY, label: 'Today', sub: 'no change', what: `The text has not changed since ${fmtDay(E.lastEdit)}`, hit: [], noted: [] });
const stopIndex = day => { let k = 0; STOPS.forEach((s, i) => { if (s.day <= day) k = i; }); return k; };

// ---------- eras (who wrote it) ----------
const ERA_ENDS = [17950000, 18500000, 19000000, 19300000, 19600000];
const eraOf = h => { if (h.by === 0) return 0; let k = 1; for (const e of ERA_ENDS) if (h.day >= e) k++; return k; };
const ERAS = [];
for (const n of E.names) { const h = E.H.get(n), k = eraOf(h); (ERAS[k] ||= { k, names: [] }).names.push(n); }
for (const e of ERAS) {
  if (!e) continue;
  const a = E.H.get(e.names[0]), b = E.H.get(e.names[e.names.length - 1]);
  const yrs = yearOf(a.day) === yearOf(b.day) ? `${yearOf(a.day)}` : `${yearOf(a.day)}–${yearOf(b.day)}`;
  e.label = e.k === 0 ? `Original text (in force ${yrs})` : e.names.length === 1 ? `${a.id} (${yrs})` : `Amendments ${roman(e.names[0])}–${roman(e.names[e.names.length - 1])} (${yrs})`;
}

// ---------- text pieces to paragraphs ----------
// pieces: [{text, kind: 'live' | 'del' | 'mod' | 'ins', note: html | null}]
function lawHTML(pieces) {
  const paras = [];
  let cur = '', start = true;
  const wrap = { live: ['<span class="w">', '</span>'], del: ['<del class="sup">', '</del>'], mod: ['<span class="w mod">', '</span>'], ins: ['<ins class="new">', '</ins>'] };
  for (const p of pieces) {
    const parts = p.text.split('\n');
    let last = -1;
    parts.forEach((x, i) => { if (x) last = i; });
    parts.forEach((part, i) => {
      if (part) {
        let inner = esc(part);
        if (start) inner = inner.replace(/^(Section\.? [0-9]+\.)/, '<span class="lab">$1</span>');
        cur += wrap[p.kind][0] + inner + wrap[p.kind][1];
        start = false;
      }
      if (i === last && p.note) cur += ' ' + p.note;
      if (i < parts.length - 1) { if (cur) paras.push(cur); cur = ''; start = true; }
    });
  }
  if (cur) paras.push(cur);
  return paras.map(x => `<p>${x}</p>`).join('');
}
const bytesText = (b, s, e) => toText(b.subarray(s, e));

// The deviation register (data/deviations.json): where the Lean model does not follow the plain words of a clause.
const DEVS = D.deviations ?? [];
const devText = s => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');
function devHTML(name) {
  const ds = DEVS.filter(d => d.prov === name);
  if (!ds.length) return '';
  const li = ds.map(d => `<li><b>${esc(d.id)}</b> · <code>${d.defs.map(esc).join('</code>, <code>')}</code> (citations: ${d.cites.map(esc).join(', ')})<br>
    <span class="muted">The words:</span> ${devText(d.text_reading)}<br><span class="muted">Our model:</span> ${devText(d.our_reading)}<br><span class="muted">Why:</span> ${devText(d.reason)}</li>`).join('');
  return `<div class="box dev small"><b>Where the Lean model reads this clause differently from the words</b> (${ds.length}; the register is <code>data/deviations.json</code>, and each entry is checked against the comments of the Lean file)<ul>${li}</ul></div>`;
}

function provisionPieces(name, day, showSup) {
  const h = E.H.get(name), b = E.blame(name, day), out = [];
  for (const r of b.runs) {
    if (!r.live) {
      if (!showSup) continue;
      const head = r.kind === 'repeal' ? 'Repealed' : 'Superseded';
      out.push({ text: bytesText(h.printed, r.start, r.end), kind: 'del',
        note: `<span class="note"><b>${head}</b> by ${esc(amId(r.by))}${r.sec ? ', Section ' + esc(r.sec) : ''} (${fmtDay(r.day)}). ${esc(r.why)}</span>` });
      continue;
    }
    let at = r.start;
    const ns = showSup ? b.notes.filter(n => n.start < r.end && n.end > r.start).sort((x, y) => x.start - y.start) : [];
    for (const n of ns) {
      const s = Math.max(n.start, at), e = Math.min(n.end, r.end);
      if (s > at) out.push({ text: bytesText(h.printed, at, s), kind: 'live', note: null });
      if (e > s) out.push({ text: bytesText(h.printed, s, e), kind: 'mod',
        note: `<span class="note"><b>${n.kind === 'expired' ? 'In the text; expired' : n.by === null ? 'In the text; note (' + esc(n.kind) + ')' : 'In force; effect changed'}</b>${n.by === null ? '' : ' by ' + esc(amId(n.by)) + (n.sec ? ', Section ' + esc(n.sec) : '')} (${n.by === null ? 'from ' : ''}${fmtDay(n.day)}). ${esc(n.why)}</span>` });
      at = Math.max(at, e);
    }
    if (at < r.end) out.push({ text: bytesText(h.printed, at, r.end), kind: 'live', note: null });
  }
  return { b, pieces: out };
}

// ---------- routing ----------
function parseHash() {
  let h = '';
  try { h = decodeURIComponent(location.hash.slice(1)); } catch { h = location.hash.slice(1); }
  const [head, dayText] = h.split('@');
  const out = { view: null, target: null, day: null, arg: null };
  const [v, arg] = head.split('/');
  if (VIEWS.some(x => x[0] === v)) { out.view = v; out.arg = arg ?? null; }
  else if (E.H.has(head)) { out.view = 'read'; out.target = head; }
  if (/^[0-9]{8}$/.test(dayText ?? '')) out.day = +dayText;
  return out;
}
function setHash(h) { try { history.replaceState(null, '', '#' + h); } catch { /* a sandbox can refuse; the page still works */ } }
function topHeight() { const t = $('.top'); if (t) document.documentElement.style.setProperty('--top-h', t.offsetHeight + 'px'); }

function show(view) {
  S.view = view;
  for (const [v] of VIEWS) $('#v-' + v).hidden = v !== view;
  $('#tabs').innerHTML = VIEWS.map(([v, t]) => `<a href="#${v}"${v === view ? ' aria-current="page"' : ''}>${t}</a>`).join('');
  if (!done[view] && view !== 'tour') { done[view] = true; ({ read: readShell, write: writeShell, rules: rulesShell, findings: findingsView, about: aboutView })[view](); }
  if (view === 'tour') tourRender();
  if (view === 'read') readRender();
  if (view === 'rules') rulesSync();
  topHeight();
}
function route(ev) {
  const r = parseHash();
  if (r.day !== null) S.day = r.day;
  else if (r.target || r.view === 'read') S.day = TODAY; // a link to the text with no day is the text of today
  const view = r.view ?? (location.hash.length > 1 ? S.view : 'tour');
  S.target = r.target;
  if (view === 'tour' && r.arg !== null) S.story = Math.max(0, STORIES.findIndex(s => s.id === r.arg)); // an unknown id: the first story
  show(view);
  if (view === 'tour' && ev) { window.scrollTo(0, 0); $('#tour-h').focus(); return; }
  if (view === 'write' && r.arg) loadExample(r.arg);
  if (view === 'read' && r.target) {
    const el = document.getElementById('p-' + r.target);
    if (el) { el.classList.add('target'); el.scrollIntoView({ block: 'start' }); }
  } else if (r.view) window.scrollTo(0, 0);
}

// The word form of a small count in the tour prose (mirrored in tools/tour.py): {fact:word} two, {fact:Word} Two,
// {fact:times} twice.
const SMALL = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];
const numWord = (n, fmt) => fmt === 'times' ? (n === 1 ? 'once' : n === 2 ? 'twice' : SMALL[n] + ' times')
  : fmt === 'Word' ? SMALL[n][0].toUpperCase() + SMALL[n].slice(1) : SMALL[n];

// ---------- TOUR ----------
// All prose and every number come from D.tour (data/tour.json, checked by tools/tour.py); quotes from D.tour_quotes.
const STORIES = (D.tour && D.tour.stories) || [];
const fill = (text, facts) => esc(text).replace(/\{([a-z0-9_]+)(?::(word|Word|times))?\}/g,
  (m, k, fmt) => (k in facts ? esc(fmt ? numWord(facts[k], fmt) : facts[k]) : m));
function tourRender() {
  const i = S.story, s = STORIES[i], f = s.facts, n = STORIES.length;
  const go = (j, rel, word) => `<a href="#tour/${esc(STORIES[j].id)}" rel="${rel}">${word} story: ${fill(STORIES[j].title, STORIES[j].facts)}</a>`;
  const quotes = s.quotes.map(q => {
    const c = D.tour_quotes[q.file + '#' + q.name];
    return `<figure class="tour-q"><blockquote><p>“${esc(c.says)}”</p></blockquote><figcaption class="small">${link(c.prov, c.day, `${idOf(c.prov)}, the text of ${fmtDay(c.day)}`)}</figcaption></figure>`;
  }).join('');
  $('#v-tour').innerHTML = `<article class="tour" aria-labelledby="tour-h">
   <p class="small muted tour-n">Story ${i + 1} of ${n}</p>
   <h1 id="tour-h" tabindex="-1">${fill(s.title, f)}</h1>
   <p class="lede">${fill(s.hook, f)}</p>
   <h2>The answer</h2>
   <p>${s.answer.map(a => fill(a, f)).join(' ')}</p>
   <h2>The words of the Constitution</h2>
   ${quotes}
   <h2>What Lean proves</h2>
   <p>${fill(s.scope, f)}</p>
   <ul class="plain">${s.theorems.map(t => `<li><code>${esc(t.name)}</code> <span class="small muted">in ${esc(t.file)}</span><br>${fill(t.says, f)}</li>`).join('')}</ul>
   <section class="box caution" aria-labelledby="tour-nc"><h2 id="tour-nc">Do not conclude</h2>
    <ul>${s.not_conclude.map(x => `<li>${fill(x, f)}</li>`).join('')}</ul></section>
   <div class="tour-interaction" data-kind="${esc(s.interaction.kind)}"></div>
   <nav class="tour-nav" aria-label="Stories of the tour">
    <div class="btns">${i > 0 ? go(i - 1, 'prev', 'Previous') : ''}${i < n - 1 ? go(i + 1, 'next', 'Next') : ''}</div>
    <ol>${STORIES.map((x, j) => `<li><a href="#tour/${esc(x.id)}"${j === i ? ' aria-current="step"' : ''}>${fill(x.title, x.facts)}</a>${j === i ? ' <span class="small muted">(this story)</span>' : ''}</li>`).join('')}</ol>
   </nav>
  </article>`;
  CONTROLS[s.interaction.kind]($('#v-tour .tour-interaction'), s);
}

/*TOUR-CALC-BEGIN*/
// The calculators of the tour controls: pure, from the facts of a story and the engine (least, threeFourths).
// Each mirrors a model of USC/; tools/tour_controls.mjs runs them headless on the boundary inputs.
const CALC = {
  // Model.tenure: time served of another person's term, then the elected terms that remain
  tenure(f, days) {
    const elections = days <= f.served_years * f.year_days ? f.elections_normal : f.elections_after;
    return { elections, total: days + elections * f.term_years * f.year_days };
  },
  // a majority of the whole number of Electors appointed; else the House chooses
  electors(f, a, b) {
    const majority = least((y, n) => n < y + y, f.appointed);
    return { majority, sum: a + b, outcome: a + b !== f.appointed ? 'invalid' : a >= majority ? 'A' : b >= majority ? 'B' : 'house' };
  },
  // Elections.houseChooses: one vote for each State; the quorum of Amendment XII (the least count present), and a majority
  // of all the States (not of the States present). The States present that vote for neither candidate are divided.
  house(f, a, b, absent) {
    const need = least((y, n) => n < y + y, f.states), quorum = least((y, n) => n + n <= y + y + y, f.states), present = f.states - absent;
    return { need, quorum, present, outcome: absent > f.states || a + b > present ? 'invalid' : present < quorum ? 'noquorum'
      : a >= need ? 'A' : b >= need ? 'B' : 'none' };
  },
  // Article V: threeFourths of the engine; the least yes count, and the least count of States that do not ratify and block
  ratification(states, yes) {
    const min = least(threeFourths, states);
    return { valid: yes <= states, ratified: yes <= states && threeFourths(yes, states), leastYes: min, leastBlock: states - min + 1 };
  },
  // Succession.step for the events of the control. 'answer' is the phase of the first clock, 'others' is declaredByOthers.
  succession(f, p, e) {
    if (e === 'dayPasses' && p.phase === 'answer') return p.day < f.days_timely ? { phase: 'answer', day: p.day + 1 } : { phase: 'normal', day: 0 };
    if (e === 'dayPasses' && p.phase === 'congress') return p.day < f.congress_days ? { phase: 'congress', day: p.day + 1 } : { phase: 'normal', day: 0 };
    if (e === 'othersDeclare' && p.phase === 'answer') return { phase: 'congress', day: 0 };
    if (e === 'othersDeclare' && p.phase === 'normal') return { phase: 'others', day: 0 };
    if (e === 'voteYes' && p.phase === 'congress') return { phase: 'others', day: 0 };
    if (e === 'voteNo' && p.phase === 'congress') return { phase: 'normal', day: 0 };
    return p;
  },
  // Entrenchment.Lawful: if the provisos stand, each protected feature that stands must stand after the step
  whole: () => ({ provisos: true, importation: true, capitation: true, equalSuffrage: true, other: true }),
  entrenchment(selfProtecting, c, step) {
    const protects = k => k === 'equalSuffrage' || (selfProtecting && k === 'provisos');
    const next = step === 'first' ? { ...c, provisos: false } : Object.fromEntries(Object.keys(c).map(k => [k, false]));
    const lawful = !c.provisos || Object.keys(c).every(k => !protects(k) || !c[k] || next[k]);
    return { lawful, c: lawful ? next : c, blocked: lawful ? [] : Object.keys(c).filter(k => c[k] && !next[k]),
      stands: Object.keys(c).every(k => !protects(k) || (lawful ? next : c)[k]) };
  },
  // Presentment.tenDayDeadline, read from the facts: the weekday of presentment (an index of f.weekdays), the last day
  // of the window in calendar days after presentment, and its weekday
  presentment(f, i) {
    const days = f.deadlines[i];
    return { presented: f.weekdays[i], days, last: f.weekdays[(i + days) % f.weekdays.length] };
  },
  // The effect checkpoint (an index of f.effect_points) and the count of example laws that clear the amendment there:
  // both are facts that tools/tour.py checks with the Python mirror of Compensation.clearsTwentySeventh
  compensation(f, i) {
    return { effect: f.effect_points[i], clear: f.clear_counts[i] };
  },
};
// The words of the control outputs: pure, so that tools/tour.py --page checks them headless (through tools/tour_controls.mjs).
const plural = (n, unit) => `${n} ${unit}${n === 1 ? '' : 's'}`;
const FEATURE_NAMES = { provisos: 'The provisos of Article V (the limit)', importation: 'The migration or importation clause',
  capitation: 'The capitation clause', equalSuffrage: 'Equal suffrage of the States in the Senate', other: 'All other provisions (as one feature)' };
const SAY = {
  tenure(f, days) {
    const r = CALC.tenure(f, days);
    return `Days served: ${days}. Elections left: ${r.elections}. Total modeled tenure: ${plural(r.total, 'day')} `
      + `(${plural(Math.floor(r.total / f.year_days), 'year')} and ${plural(r.total % f.year_days, 'day')}, at ${plural(f.year_days, 'day')} a year).`;
  },
  electors(f, a, b) {
    const r = CALC.electors(f, a, b);
    return `Votes: ${a} for A and ${b} for B, ${r.sum} in all. ` + (r.outcome === 'invalid' ? `Not a count: the votes must sum to the ${plural(f.appointed, 'Elector')} appointed.`
      : r.outcome === 'house' ? `No candidate has a majority (${r.majority}): the House chooses.` : `Candidate ${r.outcome} has a majority (${r.majority} or more): elected.`);
  },
  house(f, ha, hb, hx) {
    const h = CALC.house(f, ha, hb, hx);
    return `States: ${ha} for A, ${hb} for B, ${h.outcome === 'invalid' ? '' : `${h.present - ha - hb} present and divided, `}${hx} absent. `
      + (h.outcome === 'invalid' ? `Not a count: there are ${plural(f.states, 'State')}, and a State that votes must be present.`
      : h.outcome === 'noquorum' ? `No quorum: members from ${plural(h.quorum, 'State')} must be present, and the members present come from ${plural(h.present, 'State')}. The House cannot choose.`
      : h.outcome === 'none' ? `No candidate has ${plural(h.need, 'State')}: the House has not chosen.` : `Candidate ${h.outcome} has ${plural(h.need, 'State')} or more: the House chooses ${h.outcome}.`);
  },
  ratification(n, y) {
    const r = CALC.ratification(n, y);
    return (r.valid ? `Ratifications: ${y} of ${n}. ${r.ratified ? 'Ratified' : 'Not ratified'}. ` : `Not a count: the total is ${plural(n, 'State')}. `)
      + `The least yes count: ${r.leastYes}. The least count of States that do not ratify and block it: ${r.leastBlock}.`;
  },
  succession(f, p) {
    const clock = p.phase === 'answer' ? `the clock for an answer, day ${p.day} of ${f.days_timely}; an answer now is in time`
      : p.phase === 'congress' ? `the clock of Congress, day ${p.day} of ${f.congress_days}` : 'no clock';
    const phase = { answer: 'the time for an answer', congress: 'Congress has the issue', others: 'the declaration of the Vice President and the officers stands', normal: 'normal' }[p.phase];
    const who = p.phase === 'normal' ? 'the President' : `the Vice President, as Acting President${p.phase === 'answer' ? ' (the reading of this model)' : ''}`;
    return `Phase: ${phase}. Clock: ${clock}. The powers: ${who}.`;
  },
  entrenchment(c, last) {
    const blocked = last ? last.blocked : [];
    return (last ? `The last step is ${last.lawful ? 'lawful' : 'blocked'}. ` : '')
      + Object.keys(c).map(k => `${FEATURE_NAMES[k]}: ${!c[k] ? 'removed' : blocked.includes(k) ? 'blocked (it stands)' : 'standing'}.`).join(' ');
  },
  presentment(f, i) {
    const r = CALC.presentment(f, i);
    return `Presented on a ${r.presented}. The last day of the window is ${plural(r.days, 'calendar day')} after presentment, a ${r.last}: `
      + `the day on which the count of days after presentment (Sundays excepted) reaches ${f.counted_days}.`;
  },
  compensation(f, i) {
    const r = CALC.compensation(f, i);
    return `Effect checkpoint: ${r.effect}. The election is at checkpoint ${f.election}, and the laws are enacted at checkpoints `
      + `${f.enactments.join(', ')}. Laws that clear the ${f.amendment}: ${r.clear} of ${f.enactments.length}.`;
  },
};
/*TOUR-CALC-END*/

// The seven controls: native elements, one polite live output each, and the model limit of the story beside it.
const limitNote = s => `<p class="small"><b>Model limit:</b> ${fill(s.not_conclude[0], s.facts)}</p>`;
const intOf = (el, lo) => Math.max(lo, Math.floor(+el.value || 0));
const CONTROLS = {
  tenure(el, s) {
    const f = s.facts;
    el.innerHTML = `<fieldset class="tour-ctl"><legend>Try it: time served of another person's term</legend>
     <label for="tc-days">Days served (from 0 to ${f.slider_max_days})</label>
     <input type="range" id="tc-days" min="0" max="${f.slider_max_days}" step="1" value="${f.served_exact_days}" list="tc-stops">
     <datalist id="tc-stops"><option value="${f.served_exact_days}"></option><option value="${f.served_more_days}"></option></datalist>
     <div class="btns"><button type="button" data-v="${f.served_exact_days}">Exactly ${plural(f.served_years, 'year')} (${plural(f.served_exact_days, 'day')})</button>
      <button type="button" data-v="${f.served_more_days}">One day more (${plural(f.served_more_days, 'day')})</button></div>
     <output for="tc-days" id="tc-out" aria-live="polite"></output></fieldset>${limitNote(s)}`;
    const input = $('#tc-days', el), out = $('#tc-out', el);
    const update = () => {
      out.textContent = SAY.tenure(f, intOf(input, 0));
    };
    input.addEventListener('input', update);
    el.querySelectorAll('button[data-v]').forEach(b => b.addEventListener('click', () => { input.value = b.dataset.v; update(); }));
    update();
  },
  electors(el, s) {
    const f = s.facts;
    el.innerHTML = `<fieldset class="tour-ctl"><legend>Try it: electoral votes (${plural(f.appointed, 'Elector')} appointed)</legend>
     <label for="tc-a">Votes for candidate A</label> <input type="number" id="tc-a" min="0" max="${f.appointed}" value="${f.each_side}">
     <label for="tc-b">Votes for candidate B</label> <input type="number" id="tc-b" min="0" max="${f.appointed}" value="${f.each_side}">
     <output id="tc-out" aria-live="polite"></output></fieldset>
     <fieldset class="tour-ctl"><legend>Then the House: one vote for each of ${plural(f.states, 'State')}</legend>
     <label for="tc-ha">States for candidate A</label> <input type="number" id="tc-ha" min="0" max="${f.states}" value="${f.house_short}">
     <label for="tc-hb">States for candidate B</label> <input type="number" id="tc-hb" min="0" max="${f.states}" value="${f.house_short}">
     <label for="tc-hx">States with no member present (absent)</label> <input type="number" id="tc-hx" min="0" max="${f.states}" value="0">
     <output id="tc-hout" aria-live="polite"></output></fieldset>${limitNote(s)}`;
    const update = () => {
      $('#tc-out', el).textContent = SAY.electors(f, intOf($('#tc-a', el), 0), intOf($('#tc-b', el), 0));
      $('#tc-hout', el).textContent = SAY.house(f, intOf($('#tc-ha', el), 0), intOf($('#tc-hb', el), 0), intOf($('#tc-hx', el), 0));
    };
    el.addEventListener('input', update);
    update();
  },
  ratification(el, s) {
    const f = s.facts;
    el.innerHTML = `<fieldset class="tour-ctl"><legend>Try it: ratification by ${esc(f.fraction)} of the States</legend>
     <label for="tc-n">States in total</label> <input type="number" id="tc-n" min="1" value="${STATES}">
     <label for="tc-y">States that ratify</label> <input type="number" id="tc-y" min="0" value="${f.ratify_short}">
     <output id="tc-out" aria-live="polite"></output></fieldset>${limitNote(s)}`;
    const update = () => {
      $('#tc-out', el).textContent = SAY.ratification(intOf($('#tc-n', el), 1), intOf($('#tc-y', el), 0));
    };
    el.addEventListener('input', update);
    update();
  },
  succession(el, s) {
    const f = s.facts, start = { phase: 'answer', day: 0 };
    let p = start;
    el.innerHTML = `<fieldset class="tour-ctl"><legend>Try it: the events after the President declares that no inability exists</legend>
     <div class="btns"><button type="button" data-e="dayPasses">A day ends (dayPasses)</button>
      <button type="button" data-e="othersDeclare">The Vice President and the officers answer (othersDeclare)</button></div>
     <label><input type="checkbox" id="tc-yes"> Two thirds of both Houses vote that the President is unable</label>
     <div class="btns"><button type="button" data-e="vote">Congress votes (vote)</button> <button type="button" data-e="reset">Reset</button></div>
     <output id="tc-out" aria-live="polite"></output></fieldset>${limitNote(s)}`;
    const update = () => { $('#tc-out', el).textContent = SAY.succession(f, p); };
    el.querySelectorAll('button[data-e]').forEach(b => b.addEventListener('click', () => {
      const e = b.dataset.e === 'vote' ? ($('#tc-yes', el).checked ? 'voteYes' : 'voteNo') : b.dataset.e;
      p = e === 'reset' ? start : CALC.succession(f, p, e);
      update();
    }));
    update();
  },
  entrenchment(el, s) {
    let self = false, c = CALC.whole(), last = null;
    el.innerHTML = `<fieldset class="tour-ctl"><legend>Try it: the reading of the provisos (${plural(s.facts.features, 'feature')})</legend>
     <label><input type="radio" name="tc-r" value="words" checked> Words alone: the provisos protect equal suffrage only</label>
     <label><input type="radio" name="tc-r" value="self"> Self-protecting: the provisos also protect themselves</label>
     <div class="btns"><button type="button" data-step="first">First step: remove the provisos</button>
      <button type="button" data-step="second">Second step: remove every feature</button> <button type="button" data-step="reset">Reset</button></div>
     <output id="tc-out" aria-live="polite"></output></fieldset>${limitNote(s)}`;
    const update = () => { $('#tc-out', el).textContent = SAY.entrenchment(c, last); };
    el.addEventListener('change', () => { self = $('input[name="tc-r"]:checked', el).value === 'self'; c = CALC.whole(); last = null; update(); });
    el.querySelectorAll('button[data-step]').forEach(b => b.addEventListener('click', () => {
      if (b.dataset.step === 'reset') { c = CALC.whole(); last = null; } else { last = CALC.entrenchment(self, c, b.dataset.step); c = last.c; }
      update();
    }));
    update();
  },
  presentment(el, s) {
    const f = s.facts;
    el.innerHTML = `<fieldset class="tour-ctl"><legend>Try it: the weekday of presentment</legend>
     <label for="tc-w">The bill is presented on a</label> <select id="tc-w">${f.weekdays.map((w, i) =>
       `<option value="${i}"${w === f.max_weekday ? ' selected' : ''}>${esc(w)}</option>`).join('')}</select>
     <output for="tc-w" id="tc-out" aria-live="polite"></output></fieldset>${limitNote(s)}`;
    const update = () => { $('#tc-out', el).textContent = SAY.presentment(f, intOf($('#tc-w', el), 0)); };
    el.addEventListener('change', update);
    update();
  },
  compensation(el, s) {
    const f = s.facts;
    el.innerHTML = `<fieldset class="tour-ctl"><legend>Try it: the effect checkpoint of the example laws</legend>
     <label for="tc-p">Proposed effect checkpoint</label> <select id="tc-p">${f.effect_points.map((p, i) =>
       `<option value="${i}">${p}</option>`).join('')}</select>
     <output for="tc-p" id="tc-out" aria-live="polite"></output></fieldset>${limitNote(s)}`;
    const update = () => { $('#tc-out', el).textContent = SAY.compensation(f, intOf($('#tc-p', el), 0)); };
    el.addEventListener('change', update);
    update();
  },
};

// ---------- READ ----------
function readShell() {
  const groups = [];
  for (const n of E.names) {
    const h = E.H.get(n), g = h.by > 0 ? 'Amendments' : h.id.split(',')[0];
    if (!groups.length || groups[groups.length - 1].g !== g) groups.push({ g, names: [] });
    groups[groups.length - 1].names.push(n);
  }
  S.groups = groups;
  $('#v-read').innerHTML = `
  <h1>The text, on any day</h1>
  <p class="lede">Each provision as it was in force on the day that you select. The words are the words as ratified; later amendments do not edit the old text, so which words are superseded is a reading (see About).</p>
  <div class="stops" id="stops" role="group" aria-label="Days on which the text changed">${STOPS.map((s, i) => `<button type="button" data-i="${i}" aria-pressed="false" title="${esc(s.what)}"><b>${esc(s.label)}</b><span>${esc(s.sub)}</span></button>`).join('')}</div>
  <div class="daybar">
   <div class="dayrow">
    <button type="button" id="prev" aria-label="Earlier change">◀</button>
    <input type="range" id="slider" min="0" max="${STOPS.length - 1}" step="1" aria-label="Day (each step is a day on which the text changed)">
    <button type="button" id="next" aria-label="Later change">▶</button>
   </div>
   <div class="daylabel" id="daylabel" aria-live="polite"></div>
  </div>
  <div class="toggles">
   <label><input type="checkbox" id="t-sup"> Show superseded words</label>
   <label><input type="checkbox" id="t-blame"> Mark each word by who wrote it</label>
  </div>
  <label class="jump">Go to a provision
   <select id="jump"><option value="">Select…</option>${groups.map(g => `<optgroup label="${esc(g.g)}">${g.names.map(n => `<option value="${n}">${esc(idOf(n))}</option>`).join('')}</optgroup>`).join('')}</select>
  </label>
  <div id="readnote"></div>
  <div id="provs"></div>`;
  const go = i => setDay(STOPS[Math.max(0, Math.min(STOPS.length - 1, i))].day);
  $('#stops').addEventListener('click', e => { const b = e.target.closest('button'); if (b) go(+b.dataset.i); });
  $('#slider').addEventListener('input', e => go(+e.target.value));
  $('#prev').addEventListener('click', () => { const i = stopIndex(S.day); go(STOPS[i].day < S.day ? i : i - 1); });
  $('#next').addEventListener('click', () => go(stopIndex(S.day) + 1));
  $('#t-sup').addEventListener('change', e => { S.sup = e.target.checked; readRender(true); });
  $('#t-blame').addEventListener('change', e => { S.blame = e.target.checked; readRender(true); });
  $('#jump').addEventListener('change', e => {
    const n = e.target.value;
    if (!n) return;
    S.target = n; setHash(n + (S.day === TODAY ? '' : '@' + S.day));
    document.querySelectorAll('.prov.target').forEach(x => x.classList.remove('target'));
    const el = document.getElementById('p-' + n);
    if (el) { el.classList.add('target'); el.scrollIntoView({ block: 'start' }); }
    e.target.value = '';
  });
}
function setDay(day) {
  S.day = day;
  setHash((S.view === 'read' ? (S.target ?? 'read') : S.view) + (day === TODAY ? '' : '@' + day));
  if (S.view === 'read') readRender(true);
  if (S.view === 'rules') rulesSync();
}
function readRender(keep) {
  // keep the provision that the reader looks at in the same place
  let anchor = null, off = 0;
  if (keep) {
    const top = ($('.top')?.offsetHeight ?? 0) + ($('.daybar')?.offsetHeight ?? 0);
    for (const el of document.querySelectorAll('#provs .prov')) {
      const r = el.getBoundingClientRect();
      if (r.bottom > top + 4) { anchor = el.id; off = r.top; break; }
    }
    if ($('#provs').getBoundingClientRect().top > top) anchor = null;
  }
  const day = S.day, i = stopIndex(day), stop = STOPS[i];
  $('#slider').value = i;
  document.querySelectorAll('#stops button').forEach((b, k) => b.setAttribute('aria-pressed', k === i && stop.day === day ? 'true' : 'false'));
  let live = 0, words = 0;
  const eraWords = {};
  const html = [];
  for (const g of S.groups) {
    html.push(`<div class="group">${esc(g.g)}</div>`);
    for (const n of g.names) {
      const h = E.H.get(n), era = eraOf(h), { b, pieces } = provisionPieces(n, day, S.sup);
      const t = E.textOn(n, day);
      if (t !== null) { live++; const w = countWords(toText(t)); words += w; eraWords[era] = (eraWords[era] ?? 0) + w; }
      const head = `<h3>${link(n, day)}</h3>`;
      const cls = `prov e${era}${S.target === n ? ' target' : ''}`;
      if (b.status === 'not-yet') {
        html.push(`<article class="${cls} off" id="p-${n}">${head}<div class="meta">Not part of the text on this day. ${h.by > 0 ? 'Ratified' : 'In force'} ${fmtDay(h.day)}.</div></article>`);
        continue;
      }
      const gone = b.runs.filter(r => !r.live);
      const by = [...new Set(gone.map(r => amId(r.by)))].join(', ');
      let meta = `${h.by > 0 ? 'Ratified' : 'In force since'} ${fmtDay(h.day)}`;
      if (S.blame) meta += ` · <span class="chip"><span class="sw e${era}"></span>written by: ${esc(h.by > 0 ? h.id : 'the original text')}</span>`;
      if (b.status === 'repealed') {
        const r = gone.find(x => x.kind === 'repeal');
        meta += ` · <b>Not in force:</b> repealed by ${esc(amId(r.by))} on ${fmtDay(r.day)}.`;
        if (!S.sup) { html.push(`<article class="${cls} off" id="p-${n}">${head}<div class="meta">${meta} Turn on “Show superseded words” to read it.</div></article>`); continue; }
      } else if (gone.length && !S.sup) meta += ` · some words superseded by ${esc(by)} (not shown)`;
      else if (!S.sup && b.notes.length) meta += ` · some words have a note (${esc([...new Set(b.notes.map(x => (x.by === null ? x.kind : 'effect changed by ' + amId(x.by))))].join('; '))}): turn on “Show superseded words”`;
      html.push(`<article class="${cls}" id="p-${n}">${head}<div class="meta">${meta}</div><div class="law">${lawHTML(pieces)}</div>${devHTML(n)}</article>`);
    }
  }
  const P = $('#provs');
  P.className = S.blame ? 'blame' : '';
  P.innerHTML = html.join('');
  let hit = stop.day === day && stop.hit.length ? ` Words superseded in ${stop.hit.map(n => esc(idOf(n))).join(', ')}.` : '';
  if (stop.day === day && stop.noted.length) hit += ` A note starts on words of ${stop.noted.map(n => esc(idOf(n))).join(', ')}.`;
  const what = stop.day === day ? esc(stop.what) + '.' : `No change on this day. Last change: ${fmtDay(stop.day)}.`;
  $('#daylabel').innerHTML = `<b>${day === TODAY && TODAY > E.lastEdit ? 'Today' : fmtDay(day)}</b> — ${what}${hit} <span class="muted">${live} of ${E.names.length} provisions in force, ${num(words)} words.</span>`;
  let note = '';
  if (S.sup) note += `<div class="box info small"><del class="sup">Struck words</del> are not in force on this day; the note after them names the amendment and gives the reason from the supersession map. <span class="mod">Marked words</span> stay in the text, but a later amendment changed their effect or their time is past; the note says which. The map is a reading; no official list gives these exact words.</div>`;
  if (S.blame) note += `<div class="legend" aria-label="Who wrote the words in force on this day">${ERAS.filter(e => e && eraWords[e.k]).map(e => `<div><span class="sw e${e.k}"></span><span>${esc(e.label)}: ${num(eraWords[e.k])} words in force</span></div>`).join('')}<div class="muted">An amendment adds its own article. It does not put words into an older provision, so all words of one provision have one writer. The writer is also named below each heading.</div></div>`;
  $('#readnote').innerHTML = note;
  if (anchor) { const el = document.getElementById(anchor); if (el) window.scrollBy(0, el.getBoundingClientRect().top - off); }
}

// ---------- WRITE ----------
const billDay = () => (D.bills[0] && Number.isInteger(D.bills[0].day) ? D.bills[0].day : TODAY);
function writeShell() {
  $('#v-write').innerHTML = `
  <h1>Write an amendment</h1>
  <p class="lede">Write a bill, and the engine in this page applies it to the text of today. It shows if each clause fits the exact words, what changes, which tests of the test suite would no longer hold, and what lint finds.</p>
  <div class="box info">
   <p><b>A test that falls is information, not a fault.</b> Each test says that some exact words are in force. A bill that removes those words makes the test fall. The page does not say that a change is good or bad.</p>
   <p style="margin:0">The bills marked <span class="tag hyp">hypothetical</span> are not proposals of Congress. They are here only to show the tool. A historical proposal is applied to the text of today, not to the text of its year.</p>
  </div>
  <div class="row two">
   <label>Load an example bill
    <select id="ex">${D.bills.map(b => `<option value="${esc(b.name)}">${esc(b.title ?? b.name)}</option>`).join('')}</select></label>
   <button type="button" id="exload" class="primary">Load</button>
  </div>
  <div id="billinfo"></div>
  <label for="bill">The bill (JSON, the format of docs/formats.md)</label>
  <textarea id="bill" spellcheck="false" autocapitalize="off" autocomplete="off" aria-describedby="billhelp"></textarea>
  <p class="small muted" id="billhelp">The engine uses <code>day</code> and <code>clauses</code>. A clause has a string <code>sec</code> and one of <code>create</code>, <code>strike</code> (with <code>in</code>, and <code>within</code> if the words are there more than one time) or <code>repeal</code>. The result changes while you type.</p>
  <details id="formbox"><summary>Add a clause without typing JSON</summary><div class="in">
   <div class="row form2">
    <label>What the clause does
     <select id="f-op"><option value="create">Create a new article</option><option value="strike">Strike words from a provision</option><option value="repeal">Repeal a provision</option></select></label>
    <label>Section of your proposal (can be empty)<input type="text" id="f-sec" autocomplete="off"></label>
   </div>
   <div data-for="create">
    <div class="row form2">
     <label>Name (a-z, 0-9, _)<input type="text" id="f-name" autocapitalize="off" autocomplete="off"></label>
     <label>Name for display<input type="text" id="f-id" autocomplete="off"></label>
    </div>
    <label>Title<input type="text" id="f-title" autocomplete="off"></label>
    <label style="margin-top:10px">Text (one paragraph on each line)<textarea id="f-text" rows="4"></textarea></label>
   </div>
   <div data-for="strike repeal">
    <label>Provision<select id="f-prov">${E.names.map(n => `<option value="${n}">${esc(idOf(n))} (${n})</option>`).join('')}</select></label>
   </div>
   <div data-for="strike">
    <label style="margin-top:10px">Words to strike (exact: the same letters, spaces and punctuation)<textarea id="f-words" rows="2"></textarea></label>
    <label style="margin-top:10px">Within (only if the words are in the text more than one time: words that are in the text one time, before them)<input type="text" id="f-within" autocomplete="off"></label>
   </div>
   <div class="btns"><button type="button" id="f-add" class="primary">Add the clause</button><button type="button" id="f-pop">Remove the last clause</button><button type="button" id="f-new">Start an empty bill</button></div>
   <p class="small" id="f-msg" role="status"></p>
  </div></details>
  <div id="result" aria-live="polite"></div>`;
  const ta = $('#bill');
  let timer = 0;
  ta.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(runBill, 180); });
  $('#exload').addEventListener('click', () => loadExample($('#ex').value));
  const ops = () => { const op = $('#f-op').value; document.querySelectorAll('#formbox [data-for]').forEach(x => { x.hidden = !x.dataset.for.split(' ').includes(op); }); };
  $('#f-op').addEventListener('change', ops); ops();
  const current = () => { try { const b = JSON.parse(ta.value); return b && typeof b === 'object' && !Array.isArray(b) ? b : null; } catch { return null; } };
  const put = b => { ta.value = JSON.stringify(b, null, 1); runBill(); };
  const msg = t => { $('#f-msg').textContent = t; };
  $('#f-new').addEventListener('click', () => { put({ name: 'MyBill', title: '', day: billDay(), clauses: [] }); msg('An empty bill. Add a clause.'); });
  $('#f-pop').addEventListener('click', () => { const b = current(); if (!b || !Array.isArray(b.clauses) || !b.clauses.length) return msg('There is no clause to remove.'); b.clauses.pop(); put(b); msg('Removed the last clause.'); });
  $('#f-add').addEventListener('click', () => {
    let b = current();
    if (!b) { if (ta.value.trim() !== '') return msg('The text in the box is not valid JSON. Correct it, or start an empty bill.'); b = { name: 'MyBill', title: '', day: billDay(), clauses: [] }; }
    if (!Array.isArray(b.clauses)) b.clauses = [];
    const op = $('#f-op').value, sec = $('#f-sec').value;
    let c;
    if (op === 'create') {
      let text = $('#f-text').value.replace(/\r\n?/g, '\n');
      if (text !== '' && !text.endsWith('\n')) text += '\n';
      c = { sec, create: $('#f-name').value.trim(), id: $('#f-id').value, title: $('#f-title').value, text };
    } else if (op === 'strike') {
      c = { sec, in: $('#f-prov').value };
      if ($('#f-within').value !== '') c.within = $('#f-within').value;
      c.strike = $('#f-words').value;
    } else c = { sec, repeal: $('#f-prov').value };
    b.clauses.push(c); put(b); msg(`Added clause number ${b.clauses.length}. See the result below.`);
  });
  // a free name for a new article: the next amendment number
  const next = Math.max(0, ...Object.keys(E.amendDay).map(Number)) + 1;
  $('#f-name').value = 'am' + next; $('#f-id').value = 'Proposed article'; $('#f-title').value = 'Proposed article';
  if (D.bills.length) loadExample(D.bills[0].name); else put({ name: 'MyBill', title: '', day: billDay(), clauses: [] });
}
function loadExample(name) {
  const b = D.bills.find(x => x.name === name);
  if (!b || !$('#bill')) return;
  $('#ex').value = b.name;
  $('#bill').value = JSON.stringify(b, null, 1);
  runBill();
}
function billInfo(b) {
  if (!b || typeof b !== 'object' || Array.isArray(b) || !(b.title || b.status || b.note)) return '';
  const src = Array.isArray(b.source) ? b.source.filter(s => typeof s === 'string' && /^https?:\/\//.test(s)) : [];
  const kind = b.kind === 'hypothetical' ? '<span class="tag hyp">hypothetical</span> ' : b.kind === 'historical' ? '<span class="tag">historical proposal</span> ' : '';
  return `<div class="box small"><p>${kind}<b>${esc(b.title ?? b.name ?? '')}</b></p>
   ${b.status ? `<p>${esc(b.status)}</p>` : ''}${b.note ? `<p>${esc(b.note)}</p>` : ''}
   ${b.kind === 'historical' ? `<p>Text compared word for word with a source: ${b.confirmed === true ? 'yes' : 'no'}.</p>` : ''}
   ${src.length ? `<p style="margin:0">Sources: ${src.map((s, i) => `<a href="${esc(s)}" rel="noopener noreferrer">[${i + 1}]</a>`).join(' ')}</p>` : ''}</div>`;
}
const testByName = new Map(D.charter.tests.map(t => [t.name, t]));
function runBill() {
  const out = $('#result'), src = $('#bill').value;
  let bill;
  try { bill = JSON.parse(src); } catch (e) {
    $('#billinfo').innerHTML = '';
    out.innerHTML = `<div class="verdict no"><h3>The text is not valid JSON</h3><p>${esc(e.message)}</p><p class="small muted" style="margin:0">The engine did not run. This is an error of the notation, not of the bill.</p></div>`;
    return;
  }
  $('#billinfo').innerHTML = billInfo(bill);
  let r;
  try { r = E.report(bill); } catch (e) {
    out.innerHTML = `<div class="verdict no"><h3>The engine could not read this bill</h3><p>${esc(e.message)}</p></div>`;
    return;
  }
  const o = r.outcome;
  if (!o.accepted) {
    const e = o.error;
    out.innerHTML = `<div class="verdict no"><h3>Refused</h3>
     <p>${esc(e.message)}</p>
     <p class="small">Error kind <code>${esc(e.kind)}</code>${e.clause !== null ? ` · clause number ${e.clause + 1}${e.sec !== null ? ` (section “${esc(e.sec)}”)` : ''}` : ''}${e.prov !== null ? ` · provision ${esc(idOf(e.prov))} (<code>${esc(e.prov)}</code>)` : ''}${e.count !== null ? ` · places: ${e.count}` : ''}</p>
     ${e.nearest !== null ? `<div class="near"><span class="small muted" style="font-family:var(--sans)">Nearest words in the text:</span><br>“${esc(e.nearest)}”</div>` : ''}
     <p class="small muted" style="margin:8px 0 0">A refused bill changes nothing. The first clause that does not fit stops the bill.</p></div>`;
    return;
  }
  const n = D.charter.tests.length, f = o.fall.length;
  const stepText = s => (s.op === 'create' ? `creates <code>${esc(s.prov)}</code> (${num(s.added)} bytes)`
    : s.op === 'repeal' ? `repeals ${esc(idOf(s.prov))} (${num(s.removed)} bytes)` : `strikes ${num(s.removed)} bytes of ${esc(idOf(s.prov))} at byte ${num(s.at)}`);
  const views = r.views.map(v => {
    const pieces = v.runs.map(x => ({ text: bytesText(v.base, x.start, x.end), kind: x.live ? (v.created ? 'ins' : 'live') : 'del', note: null }));
    const tag = v.created ? (v.after === null ? 'created, then repealed' : 'new') : v.after === null ? 'repealed' : 'words struck';
    return `<article class="prov diff"><h3>${esc(v.id)} <span class="tag">${tag}</span></h3><div class="meta"><code>${esc(v.prov)}</code> · ${v.before ? num(v.before.length) : 0} bytes before, ${v.after ? num(v.after.length) : 0} after</div>
     <div class="law">${lawHTML(pieces)}</div>
     ${!v.created && v.after !== null ? `<details><summary>The text after the bill</summary><div class="in law">${lawHTML([{ text: toText(v.after), kind: 'live', note: null }])}</div></details>` : ''}</article>`;
  }).join('');
  const av = o.lint.article_v;
  const groups = [...new Set(D.charter.tests.map(t => t.group))];
  out.innerHTML = `<div class="verdict ok"><h3>Accepted: each clause fits the exact words</h3>
    <ul class="plain small">${o.steps.map((s, i) => `<li>Clause number ${i + 1}${s.sec ? ` (section “${esc(s.sec)}”)` : ''}: ${stepText(s)}</li>`).join('')}</ul>
    <p class="small muted" style="margin:0">Applied to the text of ${fmtDay(r.day)}. “Accepted” says only that the bill can be applied to the words. It says nothing about the bill.</p></div>
   <h2>What changes</h2>
   <p class="small muted"><del class="sup">Struck words</del> leave the text. <ins class="new">Underlined words</ins> are new.</p>
   ${views}
   <h2>The test suite</h2>
   <p><b>${n - f} of ${n}</b> tests still hold. <b>${f}</b> would no longer hold${f ? ':' : '.'}</p>
   ${f ? `<ul class="plain">${o.fall.map(name => { const t = testByName.get(name); return `<li><b>${esc(t.doc)}</b><br><span class="small muted"><code>${esc(name)}</code> · group ${esc(t.group)}</span></li>`; }).join('')}</ul>
   <p class="small muted">A test that falls is information about the bill. It is not an error.</p>` : `<p class="small muted">The tests are about exact words. A bill that changes the effect of words but leaves the words makes no test fall.</p>`}
   <details><summary>All ${n} tests</summary><div class="in">${groups.map(g => `<h4 class="group" style="margin-top:12px">${esc(g)}</h4><ul class="plain small">${D.charter.tests.filter(t => t.group === g).map(t => `<li>${o.fall.includes(t.name) ? '<b>✗ would no longer hold</b>' : '✓ holds'} — ${esc(t.doc)}</li>`).join('')}</ul>`).join('')}</div></details>
   <h2>Lint: cross-references</h2>
   <p>${o.lint.refs} references in the text after the bill. ${o.lint.dangling.length} point at text that is not in force${o.lint.dangling.length ? ':' : '.'}</p>
   <ul class="plain">${o.lint.dangling.map(d => `<li>${esc(idOf(d.in))}: “${esc(d.ref)}” → <code>${esc(d.target)}</code>: ${esc(d.why)}.<br><span class="small"><span class="tag">${d.new ? 'new with this bill' : 'there before the bill'}</span>${d.repeals ? ' These words are the repeal itself, so the finding is expected.' : ''}</span></li>`).join('')}</ul>
   <p class="small muted">Lint reads words. It proves nothing; it shows where to look.</p>
   <h2>Article V</h2>
   <dl class="kv"><dt>To propose</dt><dd>two thirds of each House: ${av.house[0]} of ${av.house[1]} and ${av.senate[0]} of ${av.senate[1]}</dd>
    <dt>To ratify</dt><dd>three fourths of the States: ${av.states[0]} of ${av.states[1]}</dd></dl>
   <p class="small muted">${av.house[1]}, ${av.senate[1]} and ${av.states[1]} are parameters; they are not in the Constitution. The numbers are for all members; the practice of Congress counts two thirds of the members present. The numbers are the same for each bill.</p>
   ${av.equal_suffrage ? `<div class="box info small"><p><b>Equal suffrage in the Senate.</b> The bill removes these words:</p><ul>${av.lost.map(x => `<li>${esc(idOf(x.prov))}: “${esc(x.words)}”</li>`).join('')}</ul><p style="margin:0">Article V says that no State loses its equal suffrage in the Senate without its consent. The tool reads words only. It does not say what the legal effect is.</p></div>` : `<p class="small">The bill does not remove the words that the tool watches for equal suffrage in the Senate.</p>`}
   ${av.senate_words.length ? `<p class="small">Note: the new words say ${av.senate_words.map(w => `“${esc(w)}”`).join(', ')}. The tool cannot tell if new words change equal suffrage.</p>` : ''}`;
}

// ---------- RULES ----------
const RULES = [];
for (const f of D.rules || []) {
  const h = E.H.get(f.prov);
  if (!h) continue;
  for (const r of f.rules) { const q = toBytes(r.q); RULES.push({ ...r, prov: f.prov, pos: indexOf(h.printed, q), len: q.length }); }
}
const R = { prov: '', k: '', who: '', gone: false, limit: 40, actor: '*' };
const KLABEL = { power: 'power', duty: 'duty', ban: 'ban', right: 'right' };
function rulesShell() {
  const count = key => { const m = new Map(); for (const r of RULES) m.set(r[key], (m.get(r[key]) ?? 0) + 1); return m; };
  const opt = (m, label) => [...m].map(([v, n]) => `<option value="${esc(v)}">${esc(label ? label(v) : v)} (${n})</option>`).join('');
  const byProv = count('prov'), byK = new Map([...count('k')].sort((a, b) => b[1] - a[1])), byWho = new Map([...count('who')].sort((a, b) => b[1] - a[1]));
  const P = D.powers;
  $('#v-rules').innerHTML = `
  <h1>Rules</h1>
  <p class="lede">${num(RULES.length)} rules that readers took from the text, one or more for each paragraph. Each rule has the exact words that it comes from. A rule is a reading of the words, not law.</p>
  <label>Day<select id="r-day">${STOPS.map(s => `<option value="${s.day}">${s.label === 'Today' ? 'Today' : fmtDay(s.day)} — ${esc(s.sub)}</option>`).join('')}</select></label>
  <div class="filters" style="margin-top:8px">
   <label>Provision<select id="r-prov"><option value="">All provisions</option>${opt(byProv, idOf)}</select></label>
   <label>Kind<select id="r-k"><option value="">All kinds</option>${opt(byK)}</select></label>
   <label>Actor<select id="r-who"><option value="">All actors</option>${opt(byWho)}</select></label>
  </div>
  <label class="check"><input type="checkbox" id="r-gone"> Only rules whose words are not in force on this day</label>
  <p id="r-count" class="small" role="status"></p>
  <div id="r-list"></div>
  <div class="btns"><button type="button" id="r-more">Show more</button></div>
  ${P ? `<h2>Powers, duties, bans and rights of an actor, over time</h2>
  <p class="small muted">${esc(P.note ?? '')}</p>
  <label>Actor<select id="c-actor"><option value="*">All actors together</option>${[...new Set(P.days.flatMap(d => Object.keys(d.actors)))].map(a => `<option>${esc(a)}</option>`).join('')}</select></label>
  <div class="chart" id="chart"></div>
  <details><summary>The same numbers as a table</summary><div class="in tablewrap" id="c-table"></div></details>` : '<p class="muted">The table of powers over time (data/powers.json) was not there when this page was built.</p>'}`;
  for (const [id, key] of [['r-prov', 'prov'], ['r-k', 'k'], ['r-who', 'who']]) $('#' + id).addEventListener('change', e => { R[key] = e.target.value; R.limit = 40; rulesList(); });
  $('#r-gone').addEventListener('change', e => { R.gone = e.target.checked; R.limit = 40; rulesList(); });
  $('#r-more').addEventListener('click', () => { R.limit += 80; rulesList(); });
  $('#r-day').addEventListener('change', e => setDay(+e.target.value));
  if (P) {
    $('#c-actor').addEventListener('change', e => { R.actor = e.target.value; chart(); });
    let t = 0;
    window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => { if (S.view === 'rules') chart(); }, 150); });
  }
}
function rulesSync() {
  const sel = $('#r-day');
  const stop = STOPS[stopIndex(S.day)];
  const odd = $('#r-day option[data-odd]');
  if (odd) odd.remove();
  if (stop.day !== S.day) sel.insertAdjacentHTML('beforeend', `<option data-odd value="${S.day}">${fmtDay(S.day)}</option>`);
  sel.value = String(S.day);
  rulesList();
  if (D.powers) chart();
}
function rulesList() {
  const day = S.day;
  const rows = [];
  let total = 0, inForce = 0;
  for (const r of RULES) {
    if ((R.prov && r.prov !== R.prov) || (R.k && r.k !== R.k) || (R.who && r.who !== R.who)) continue;
    const st = r.pos < 0 ? 'not found' : E.spanStatus(r.prov, day, r.pos, r.len);
    if (R.gone && st === 'in force') continue;
    total++; if (st === 'in force') inForce++;
    if (rows.length < R.limit) rows.push([r, st]);
  }
  $('#r-count').textContent = `${num(total)} rules. On ${fmtDay(day)}, the words of ${num(inForce)} of them are in force.`;
  $('#r-list').innerHTML = rows.map(([r, st]) => {
    const h = E.H.get(r.prov);
    let status;
    if (st === 'in force') status = `<span class="st yes">These words are in force on ${fmtDay(day)}.</span>`;
    else if (st === 'not yet') status = `<span class="st no">Not in force on ${fmtDay(day)}: ${h.by > 0 ? 'ratified' : 'in force from'} ${fmtDay(h.day)}.</span>`;
    else {
      const c = E.spanCause(r.prov, day, r.pos, r.len);
      status = `<span class="st no">Not in force on ${fmtDay(day)}: ${esc(st)}${c ? ` by ${esc(amId(c.by))} (${fmtDay(c.day)})` : ''}.</span>`;
    }
    const extra = [];
    if (r.to) extra.push(`to: ${esc(r.to)}`);
    if (r.when) extra.push(`when: ${esc(Array.isArray(r.when) ? r.when.join('; ') : r.when)}`);
    if (r.if) extra.push(`if: ${esc([].concat(r.if).join('; '))}`);
    if (r.unless) extra.push(`unless: ${esc([].concat(r.unless).join('; '))}`);
    if (Array.isArray(r.num)) extra.push(`number: ${esc(r.num[0])} ${esc(r.num[1] ?? '')}`);
    return `<div class="rule${st === 'in force' ? '' : ' gone'}"><div class="small"><span class="tag">${esc(r.k)}</span> <b>${esc(r.who)}</b> · ${link(r.prov, day)}</div>
     <div class="what">${esc(r.what)}</div>${extra.length ? `<div class="small muted">${extra.join(' · ')}</div>` : ''}
     <blockquote>“${esc(r.q)}”</blockquote>${status}</div>`;
  }).join('') || '<p class="muted">No rule fits these filters.</p>';
  $('#r-more').hidden = total <= R.limit;
}

// the chart: four step lines (one for each counted kind) on one axis
const SHAPES = [
  (x, y) => `<circle cx="${x}" cy="${y}" r="4.5"`,
  (x, y) => `<rect x="${x - 4}" y="${y - 4}" width="8" height="8"`,
  (x, y) => `<path d="M${x} ${y - 5}L${x + 5} ${y + 4}H${x - 5}Z"`,
  (x, y) => `<path d="M${x} ${y - 5.5}L${x + 5.5} ${y}L${x} ${y + 5.5}L${x - 5.5} ${y}Z"`];
const DASH = ['', '7 3', '2 3', '9 3 2 3'];
function chart() {
  const P = D.powers, box = $('#chart');
  if (!P || !box) return;
  const kinds = P.counted_kinds || ['power', 'duty', 'ban', 'right'];
  const val = (d, k) => (R.actor === '*' ? Object.values(d.actors).reduce((n, a) => n + (a[k] ?? 0), 0) : (d.actors[R.actor]?.[k] ?? 0));
  const frac = d => yearOf(d) + (Math.floor(d / 100) % 100 - 1) / 12 + (d % 100 - 1) / 365;
  const days = P.days, x0 = Math.floor(frac(days[0].day) / 10) * 10, x1 = Math.max(frac(TODAY), frac(days[days.length - 1].day) + 1);
  const W = Math.max(300, Math.min(820, box.clientWidth - 16)), Hh = W < 500 ? 270 : 320;
  const m = { l: 36, r: 76, t: 26, b: 38 };
  const max = Math.max(1, ...days.flatMap(d => kinds.map(k => val(d, k))));
  const step = [1, 2, 5, 10, 20, 25, 50, 100, 200].find(s => max / s <= 5) ?? 500, top = Math.ceil(max / step) * step;
  const X = v => m.l + (v - x0) / (x1 - x0) * (W - m.l - m.r), Y = v => Hh - m.b - v / top * (Hh - m.t - m.b);
  let g = '';
  for (let v = 0; v <= top; v += step) g += `<line class="grid" x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${m.l - 6}" y="${Y(v) + 4}" text-anchor="end">${v}</text>`;
  const xs = W < 500 ? 50 : 25;
  for (let y = Math.ceil(x0 / xs) * xs; y <= x1; y += xs) g += `<line class="axis" x1="${X(y)}" x2="${X(y)}" y1="${Hh - m.b}" y2="${Hh - m.b + 5}"/><text x="${X(y)}" y="${Hh - m.b + 18}" text-anchor="middle">${y}</text>`;
  g += `<line class="axis" x1="${m.l}" x2="${W - m.r}" y1="${Hh - m.b}" y2="${Hh - m.b}"/>`;
  g += `<text class="ttl" x="${m.l - 28}" y="13">Rules whose words are in force (count)</text><text x="${(m.l + W - m.r) / 2}" y="${Hh - 4}" text-anchor="middle">Year</text>`;
  const ends = [];
  kinds.forEach((k, i) => {
    let d = '';
    days.forEach((p, j) => { const x = X(frac(p.day)), y = Y(val(p, k)); d += j === 0 ? `M${x.toFixed(1)} ${y.toFixed(1)}` : `H${x.toFixed(1)}V${y.toFixed(1)}`; });
    d += `H${X(x1).toFixed(1)}`;
    g += `<path class="ln k${i}" d="${d}"${DASH[i] ? ` stroke-dasharray="${DASH[i]}"` : ''}/>`;
    ends.push({ i, k, v: val(days[days.length - 1], k), y: Y(val(days[days.length - 1], k)) });
  });
  // direct labels at the right end, moved apart when they would touch
  const lab = [...ends].sort((a, b) => a.y - b.y);
  lab.forEach(e => { e.ly = e.y; });
  for (let i = 1; i < lab.length; i++) lab[i].ly = Math.max(lab[i].ly, lab[i - 1].ly + 14);
  const over = lab.length ? lab[lab.length - 1].ly - (Hh - m.b) : 0;
  if (over > 0) { lab[lab.length - 1].ly -= over; for (let i = lab.length - 2; i >= 0; i--) lab[i].ly = Math.min(lab[i].ly, lab[i + 1].ly - 14); }
  for (const e of ends) g += `${SHAPES[e.i](X(x1), e.y)} class="mk m${e.i}"/><text class="dl" x="${X(x1) + 9}" y="${e.ly + 4}">${esc(KLABEL[e.k] ?? e.k)} ${e.v}</text>`;
  g += `<line class="cross" id="c-cross" y1="${m.t}" y2="${Hh - m.b}" x1="0" x2="0" visibility="hidden"/><rect id="c-hit" x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${Hh - m.t - m.b}" fill="transparent"/>`;
  const who = R.actor === '*' ? 'all actors together' : R.actor;
  box.innerHTML = `<div class="clegend" aria-hidden="true">${kinds.map((k, i) => `<span><svg width="34" height="12" viewBox="0 0 34 12"><line class="ln k${i}" x1="1" x2="22" y1="6" y2="6"${DASH[i] ? ` stroke-dasharray="${DASH[i]}"` : ''}/>${SHAPES[i](28, 6)} class="mk m${i}"/></svg>${esc(KLABEL[k] ?? k)}</span>`).join('')}</div>
   <svg viewBox="0 0 ${W} ${Hh}" width="${W}" height="${Hh}" role="img" aria-label="Line chart: rules of kind ${kinds.join(', ')} for ${esc(who)}, from ${yearOf(days[0].day)} to ${yearOf(TODAY)}. The table below has the same numbers.">${g}</svg><div class="tip" id="c-tip" hidden></div>`;
  const hit = $('#c-hit'), tip = $('#c-tip'), cross = $('#c-cross'), svg = $('svg[role=img]', box);
  const move = ev => {
    const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * (W / r.width);
    const yr = x0 + (px - m.l) / (W - m.l - m.r) * (x1 - x0);
    let p = days[0];
    for (const d of days) if (frac(d.day) <= yr) p = d;
    cross.setAttribute('x1', px); cross.setAttribute('x2', px); cross.setAttribute('visibility', 'visible');
    tip.hidden = false;
    tip.innerHTML = `<b>From ${fmtDay(p.day)}</b>${kinds.map(k => `${esc(KLABEL[k] ?? k)}: ${val(p, k)}`).join('<br>')}`;
    const cx = px * (r.width / W) + (r.left - box.getBoundingClientRect().left);
    const left = cx > box.clientWidth / 2 ? cx - tip.offsetWidth - 12 : cx + 12;
    tip.style.left = Math.max(4, left) + 'px'; tip.style.top = (svg.offsetTop + Hh - m.b - tip.offsetHeight - 8) + 'px';
  };
  hit.addEventListener('pointermove', move); hit.addEventListener('pointerdown', move);
  hit.addEventListener('pointerleave', () => { tip.hidden = true; cross.setAttribute('visibility', 'hidden'); });
  $('#c-table').innerHTML = `<table><caption class="small muted" style="text-align:left">${esc(who)}</caption><thead><tr><th>From day</th>${kinds.map(k => `<th class="n">${esc(k)}</th>`).join('')}</tr></thead><tbody>${days.map(d => `<tr><td>${fmtDay(d.day)}</td>${kinds.map(k => `<td class="n">${val(d, k)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
}

// ---------- FINDINGS ----------
function findingsView() {
  const T = F.text, X = F.expected, M = F.mutation, today = E.stateOn(TODAY);
  const tile = (n, label) => `<div class="tile"><b>${typeof n === 'number' ? num(n) : esc(n)}</b><span>${esc(label)}</span></div>`;
  const lint = E.lintState(today), fall = E.falling(today);
  let h = `<h1>Findings</h1><p class="lede">Each number here comes from a data file when the page is built, or the engine in this page computes it from the text. No number is typed in by hand.</p>`;
  if (T) {
    h += `<h2>The text</h2><div class="tiles">${tile(T.provisions, 'provisions')}${tile(T.amendments, 'amendments')}${tile(T.words_printed, 'words as ratified')}${tile(T.words_in_force, 'words in force today')}${tile(T.words_struck, 'words superseded (struck)')}${tile(T.words_repealed, 'words repealed')}${tile(T.edits.create + T.edits.splice + T.edits.omit, 'edits in the history')}${tile(T.modified, 'passages that stay, with a note')}</div>
    <p class="small muted">The history has ${T.edits.create} creations, ${T.edits.splice} strikes and ${T.edits.omit} repeal${T.edits.omit === 1 ? '' : 's'}. Not in force today: ${T.not_in_force.map(n => link(n, TODAY)).join(', ') || 'none'}. A word is a run of characters between spaces.</p>
    <details><summary>Provisions and words in force on each day of change</summary><div class="in tablewrap"><table><thead><tr><th>Day</th><th class="n">Provisions</th><th class="n">Words</th></tr></thead><tbody>${T.per_day.map(d => `<tr><td><a href="#read@${d.day}">${fmtDay(d.day)}</a></td><td class="n">${d.provisions}</td><td class="n">${num(d.words)}</td></tr>`).join('')}</tbody></table></div></details>`;
  }
  const ent = D.supersession.entries;
  h += `<h2>The supersession map</h2><p>${ent.length} entries: ${[...new Set(ent.map(e => e.kind))].map(k => `${esc(k)} ${ent.filter(e => e.kind === k).length}`).join(', ')}. A strike or a repeal removes words from the operative text. Each other kind leaves the words and records a note.</p>
   <p class="small muted">${esc(D.supersession.note)}</p>
   <details><summary>All ${ent.length} entries</summary><div class="in"><ul class="plain small">${ent.map(e => `<li><span class="tag">${esc(e.kind)}</span> ${link(e.in, TODAY)}${e.by ? ' by ' + esc(amId(e.by)) : ''}${Number.isInteger(e.day) ? ' (from ' + fmtDay(e.day) + ')' : ''}${e.from ? `: “${esc(e.from.trim().slice(0, 70))}…”` : ''}<br>${esc(e.why ?? '')}</li>`).join('')}</ul></div></details>`;
  h += `<h2>Cross-references in the text of today</h2><p>${lint.refs} references. ${lint.dangling.length} point${lint.dangling.length === 1 ? 's' : ''} at text that is not in force${lint.dangling.length ? ':' : '.'}</p>
   <ul class="plain">${lint.dangling.map(d => `<li>${link(d.in, TODAY)}: “${esc(d.ref)}” → ${E.H.has(d.target) ? link(d.target, TODAY) : esc(d.target)}: ${esc(d.why)}.${d.repeals ? ' These words are the repeal itself, so the reference must point at text that is not in force.' : ''}</li>`).join('')}</ul>`;
  const groups = [...new Set(D.charter.tests.map(t => t.group))];
  h += `<h2>Tests and bills</h2><p>${D.charter.tests.length} tests (${groups.map(g => `${esc(g)} ${D.charter.tests.filter(t => t.group === g).length}`).join(', ')}). ${D.charter.tests.length - fall.length} hold on the text of today.</p>
   <div class="tablewrap"><table><thead><tr><th>Bill</th><th>Kind</th><th>Engine</th><th class="n">Provisions changed</th><th class="n">Tests that fall</th><th class="n">New dangling references</th></tr></thead><tbody>${D.bills.map(b => { const o = E.outcome(b); return `<tr><td><a href="#write/${esc(b.name)}">${esc(b.name)}</a></td><td>${esc(b.kind ?? '')}</td><td>${o.accepted ? 'accepted' : 'refused: ' + esc(o.error.kind)}</td><td class="n">${o.accepted ? o.changed.length : ''}</td><td class="n">${o.accepted ? o.fall.length : ''}</td><td class="n">${o.accepted ? o.lint.dangling.filter(d => d.new).length : ''}</td></tr>`; }).join('')}</tbody></table></div>
   <p class="small muted">A test that falls is information about a bill. It is not a fault. The hypothetical bills are only there to show the tool.</p>`;
  if (X) h += `<p>Spoiled bills: ${X.variants} variants made automatically from the ${X.bills} bills. ${X.refused} must be refused (${Object.entries(X.kinds).map(([k, n]) => `${esc(k)} ${n}`).join(', ')}) and ${X.accepted} must be accepted. <span class="muted">The expected outcome of each is in data/expected.json; <code>node tools/agree.mjs --page</code> runs them with the engine inside this file.</span></p>`;
  if (F.agree) h += `<h2>Two engines</h2><p>The Python engine wrote the sha256 of the operative text of ${F.agree.provisions} provisions on ${F.agree.days} days (${F.agree.change_days} days of change, the day before each, and the end of the record): ${num(F.agree.provisions * F.agree.days)} texts. <code>node tools/agree.mjs</code> compares the JavaScript engine of this page with each of them. This page cannot run that comparison by itself.</p>`;
  if (M) h += `<h2>Mutation test of the history</h2><div class="tiles">${tile(M.mutants, 'spoiled histories (mutants)')}${tile(M.mutants - M.survivors, 'rejected')}${tile(M.survivors, 'not seen (survivors)')}${tile(M.survivors_in_force, 'survivors in a provision in force')}</div>
   <div class="tablewrap"><table><thead><tr><th>Mutation</th><th class="n">Mutants</th><th class="n">Survivors</th></tr></thead><tbody>${Object.entries(M.by_mutation).map(([k, v]) => `<tr><td>${esc(k)}</td><td class="n">${v.mutants}</td><td class="n">${v.survivors}</td></tr>`).join('')}</tbody></table></div>
   ${M.list.length ? `<ul class="plain small">${M.list.map(s => `<li>Survivor: ${link(s.prov, TODAY)}, ${esc(s.op)}, mutation ${esc(s.mutation)}. ${esc(s.why ?? '')}</li>`).join('')}</ul>` : ''}`;
  const MM = F.model_mutation;
  if (MM) h += `<h2>Mutation test of the Lean model</h2><p>Each mutant changes one token in one definition of the model (a comparison, a connective, a constant or a number one larger or smaller). The Lean build runs first; only mutants that build go on to the oracle. A change that no check sees is a rule that nothing tests.</p>
   <div class="tiles">${tile(MM.mutants, 'mutants')}${tile(MM.mutants - MM.survivors - (MM.by['did not compile'] ?? 0), 'rejected by a theorem or a test')}${tile(MM.by['did not compile'] ?? 0, 'did not compile (test nothing)')}${tile(MM.survivors, 'survivors')}${MM.planted ? tile(`${MM.planted.killed} of ${MM.planted.errors}`, 'planted errors killed') : ''}</div>
   ${MM.first ? `<p><b>The first run found gaps.</b> Of ${MM.first.mutants} mutants, ${MM.first.oracle_only} were killed only by the oracle, which compares Lean with our own Python copy of the same reading: it sees a change but cannot say which version is right (${MM.first.oracle_only_defs.map(d => `<code>${esc(d)}</code>`).join(', ')}). One more rule, <code>inTime</code> (a ratification on the last day of the seven years is in time), was held by nothing: with its helper instance repaired, the change passed every theorem and the oracle. Boundary tests (<code>USC/Tests/Boundaries.lean</code>) now hold each of these rules. The second run below was made before the <code>inTime</code> examples existed; the repaired <code>inTime</code> mutant is now killed by them.</p>` : ''}
   <div class="tablewrap"><table><thead><tr><th>Second run: disposition</th><th class="n">Mutants</th></tr></thead><tbody>${Object.entries(MM.by).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<tr><td>${esc(k)}</td><td class="n">${n}</td></tr>`).join('')}</tbody></table></div>
   <p class="small muted">“Did not compile” tests nothing; “instance first” was checked by hand. A mutant changes one token, so this test cannot make a bug of a missing input. Report: <code>reports/model-mutation.md</code>.</p>`;
  const HR = F.history_replay;
  if (HR) h += `<h2>Real events through the Lean model</h2><p>${HR.checks} Lean checks run ${HR.entries} historical entries with the inputs that the record gives, and all pass; a wrong result fails the build. Some checks are boundaries next to a real event (for example 8 of 16 States, 148 of 294), not events that happened.</p>
   <div class="tablewrap"><table><thead><tr><th>Event</th><th>Definition</th><th>Result</th></tr></thead><tbody>${HR.rows.map(r => `<tr><td>${esc(r.event)}</td><td><code>${esc(r.model)}</code></td><td>${esc(r.result)}</td></tr>`).join('')}</tbody></table></div>
   <p class="small muted">Where the model takes a fact as an input (for example whether an adjournment prevented a return), the input is the fact as the record or the Court found it. No event has reached Section 4 of the 25th Amendment or a tie at the third place. Report: <code>reports/history-replay.md</code>.</p>`;
  if (RULES.length) {
    const st = {};
    for (const r of RULES) { const s = E.spanStatus(r.prov, TODAY, r.pos, r.len); st[s] = (st[s] ?? 0) + 1; }
    const kinds = new Map();
    for (const r of RULES) kinds.set(r.k, (kinds.get(r.k) ?? 0) + 1);
    const doubts = (D.rules || []).flatMap(f => (f.doubts || []).map(d => ({ ...d, prov: f.prov })));
    const dk = new Map();
    for (const d of doubts) dk.set(d.kind, (dk.get(d.kind) ?? 0) + 1);
    h += `<h2>Rules and doubts of the readers</h2><p>${num(RULES.length)} rules from ${D.rules.length} provisions. Today: ${Object.entries(st).map(([k, n]) => `${esc(k)} ${n}`).join(', ')}.</p>
     <p class="small">By kind: ${[...kinds].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${esc(k)} ${n}`).join(', ')}.</p>
     <p>${doubts.length} doubts recorded by the readers${doubts.length ? ` (${[...dk].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${esc(k)} ${n}`).join(', ')})` : ''}. A doubt is a place where the words do not give one clear rule. It is a note of a reader, not a ruling.</p>
     <details><summary>All ${doubts.length} doubts</summary><div class="in"><ul class="plain small">${doubts.map(d => `<li><span class="tag">${esc(d.kind)}</span> ${link(d.prov, TODAY)}${d.q ? `: “${esc(d.q)}”` : ''}<br>${esc(d.why ?? '')}</li>`).join('')}</ul></div></details>`;
  }
  const C = F.collation;
  if (C && C.summary) h += `<h2>The copy of the text against other copies</h2><p class="small muted">${esc(C.note)}</p>
     <dl class="kv">${C.witnesses !== null ? `<dt>copies compared</dt><dd>${C.witnesses}</dd>` : ''}${Object.entries(C.summary).map(([k, v]) => `<dt>${esc(k.replace(/_/g, ' '))}</dt><dd>${typeof v === 'object' && v !== null ? Object.entries(v).map(([a, b]) => `${esc(a)} ${esc(b)}`).join(', ') : esc(v)}</dd>`).join('')}</dl>
     ${C.patch ? `<p class="small">${C.patch.patches} corrections are proposed in data/text_patch.json (${Object.entries(C.patch.by_confidence).map(([k, n]) => `${esc(k)} confidence ${n}`).join(', ')}). ${esc(C.patch.note.split('. ').slice(0, 2).join('. '))}.</p>` : ''}`;
  if (F.history) {
    h += `<h2>History against the rules of the text</h2><p class="small muted">Records of what happened, and the places where the record and the plain rule differ or need an explanation. <code>python3 tools/history.py</code> prints the full comparison. The page states what the text says and what the record shows; it does not say that an outcome was right or wrong.</p>`;
    for (const s of F.history) h += `<details><summary>${esc(s.file)}: ${s.counts.map(([k, n]) => `${n} ${esc(k.replace(/_/g, ' '))}`).join(', ')}${s.items.length ? ` · ${s.items.length} notes` : ''}</summary><div class="in">
      <p class="small muted">${esc(s.note)}</p>${s.unconfirmed ? `<p class="small">${s.unconfirmed} value${s.unconfirmed === 1 ? ' is' : 's are'} marked “not confirmed” in the file.</p>` : ''}
      <ul class="plain small">${s.items.map(i => `<li><b>${esc(i.label)}</b>: ${esc(i.text)}</li>`).join('')}</ul>
      ${s.sources.length ? `<p class="small">Sources: ${s.sources.filter(u => /^https?:\/\//.test(u)).map((u, i) => `<a href="${esc(u)}" rel="noopener noreferrer">[${i + 1}]</a>`).join(' ')}</p>` : ''}</div></details>`;
  }
  if (F.reports && F.reports.length) h += `<h2>Reports in the repository</h2><ul class="plain small">${F.reports.map(r => `<li><code>${esc(r.file)}</code> — ${esc(r.title)} (${r.lines} lines)</li>`).join('')}</ul>`;
  $('#v-findings').innerHTML = h;
}

// ---------- ABOUT ----------
function aboutView() {
  const src = D.provisions.source || {}, T = F.text, av = articleVNumbers();
  $('#v-about').innerHTML = `<h1>About this page</h1>
  <p class="lede">The page shows what the text says on a day and what a change does to the words. It does not say that a change is good or bad.</p>
  <h2>Method</h2>
  <p><b>Two layers.</b> The <i>printed text</i> is each provision with the words as ratified. The <i>operative text</i> is what is in force on a day. Each provision has a history: one creation on its day, then dated strikes of the words that a later amendment superseded, or a repeal. The engine replays the history up to the day that you select. All positions are bytes of UTF-8.</p>
  <p><b>Two engines.</b> A Python engine (tools/check.py, tools/bills.py) and the JavaScript engine in this page (site/engine.js) were written separately from one specification (docs/formats.md). A test tool (tools/agree.mjs) runs both on the same inputs and compares the results${F.agree ? `: the operative text of each provision on ${F.agree.days} days` : ''}${F.expected ? `, the ${F.expected.bills} bills and the ${F.expected.variants} spoiled variants (accepted or refused, the error, the sha256 of each changed provision, the tests that fall, lint)` : ''}. The tool can read the engine and the data out of this file, so the file itself is tested.</p>
  <p><b>Bills.</b> A bill is a list of clauses: create a new article, strike exact words, or repeal a provision. A clause that does not find its exact words stops the bill with an error at that clause.</p>
  <p><b>Tests.</b> ${D.charter.tests.length} tests say that some exact words are in force (or are not). A bill makes a test fall when it removes those words. That is information about the bill.</p>
  <h2>What is checked, and what is not</h2>
  <ul>
   <li>Checked by test, on the cases listed above: the two engines give the same result. This is agreement on those cases. It is not a mathematical proof for all possible bills.</li>
   <li>Checked: each entry of the supersession map finds its exact words, and the replay of each history gives the stored operative text.${F.mutation ? ` ${F.mutation.mutants - F.mutation.survivors} of ${F.mutation.mutants} spoiled histories are rejected.` : ''}</li>
   <li>${D.lean ? `Lean: a build report was in the repository when this page was built (reports/lean-build.md). It is shown below, as written.` : `<b>The Lean proofs had not been compiled when this page was built.</b> The repository has Lean 4 files that state the same facts for the Lean kernel, but no compiler ran on them. Until a build report exists, treat each Lean statement as not checked.`}</li>
   <li>Not proved: that the printed text is the exact official text. It is one copy${F.collation && F.collation.witnesses ? `, compared with ${F.collation.witnesses} other copies (see Findings)` : ''}.</li>
  </ul>
  ${D.lean ? `<details><summary>reports/lean-build.md</summary><div class="in"><pre class="rep">${esc(D.lean)}</pre></div></details>` : ''}
  <h2>Limits</h2>
  <ul>
   <li><b>The supersession map is a reading.</b> A US amendment does not edit the old text. No official list gives the exact words that an amendment supersedes. Other readers can draw the lines in other places.</li>
   <li><b>The rules are readings.</b> Readers took them from the words. The counts are counts of readings; they do not measure how much power an actor has.</li>
   <li>The tests and lint read words only. They do not know case law, statutes or practice. A change that leaves the words but changes their effect is not seen.</li>
   <li>The Article V numbers (${av.house[0]} of ${av.house[1]}, ${av.senate[0]} of ${av.senate[1]}, ${av.states[0]} of ${av.states[1]}) use parameters that are not in the Constitution.</li>
   <li>The days in the history are the ratification days in the data. For some amendments the day itself is disputed (see Findings, if the history data is there).</li>
   <li><b>This is not legal advice, and it is not an official text.</b></li>
  </ul>
  <h2>Credits and sources</h2>
  <p>The method and the kernel come from <a href="https://github.com/Kuberwastaken/leanvidhan" rel="noopener noreferrer">Leanvidhan</a> (Apache License 2.0), which did this work for the Constitution of India.</p>
  <p>Text source: ${src.repository ? `<a href="${esc(src.repository)}" rel="noopener noreferrer">${esc(src.repository)}</a>` : 'see data/provisions.json'}${src.original ? ` (original text at commit <code>${esc(src.original)}</code>${src.head ? `, head <code>${esc(String(src.head).slice(0, 10))}</code>` : ''})` : ''}. ${T ? `${T.provisions} provisions, ${num(T.words_printed)} words.` : ''}</p>
  <p class="small muted">The page is one file. It makes no network request and stores nothing on your device. Links to sources open other sites only when you select them.</p>`;
}

// ---------- start ----------
window.addEventListener('hashchange', route);
window.addEventListener('resize', topHeight);
route();
}
