#!/usr/bin/env node
// The calculators of the Guided tour controls, headless.  Node, no packages, no browser.
//
//   node tools/tour_controls.mjs [--texts] [FILE.html]     default: site/index.html (the shipped page)
//
// With --texts it runs the same checks silently and prints, as JSON, the output words of the seven controls on every
// input that the checks give to a calculator, and on a few more (tools/tour.py --page checks their English).
//
// It takes the engine (between /*ENGINE-BEGIN*/ and /*ENGINE-END*/) and the calculators of site/app.js (between
// /*TOUR-CALC-BEGIN*/ and /*TOUR-CALC-END*/) out of the page, runs them as one module with the tour facts of the page,
// and compares the results on the boundary inputs with numbers typed here, independently of the facts.
import { readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), texts = args.includes('--texts');
const file = resolve(args.find(a => a !== '--texts') ?? join(ROOT, 'site/index.html'));
let failed = false;
const check = (ok, label) => { failed ||= !ok; if (!texts) console.log(`   ${ok ? 'OK  ' : 'FAIL'} ${label}`); else if (!ok) console.error(`   FAIL ${label}`); };
const done = () => { console.log('\nRESULT: ' + (failed ? 'FAIL' : 'all checks passed')); process.exit(failed ? 1 : 0); };

const html = readFileSync(file, 'utf8');
const between = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b); return i >= 0 && j > i ? html.slice(i + a.length, j) : null; };
const engine = between('/*ENGINE-BEGIN*/', '/*ENGINE-END*/'), calc = between('/*TOUR-CALC-BEGIN*/', '/*TOUR-CALC-END*/');
const dm = /<script type="application\/json" id="us-data">([\s\S]*?)<\/script>/.exec(html);
check(!!engine && !!calc && !!dm, 'the page has the engine, the tour calculators and the data');
if (failed) done();
const { CALC, SAY } = await import('data:text/javascript;base64,' + Buffer.from(engine + '\n' + calc + '\nexport { CALC, SAY };', 'utf8').toString('base64'));
const facts = Object.fromEntries(JSON.parse(dm[1]).tour.stories.map(s => [s.interaction.kind, s.facts]));
// Each input that a check below gives to a calculator is recorded, so that --texts prints the output words of exactly
// the scenarios that the checks exercise (and of the few more inputs in MORE): one table of boundary cases for both.
const seen = [];
const CALC_ = {
  tenure: (f, d) => (seen.push(() => SAY.tenure(f, d)), CALC.tenure(f, d)),
  electors: (f, a, b) => (seen.push(() => SAY.electors(f, a, b)), CALC.electors(f, a, b)),
  house: (f, a, b, x) => (seen.push(() => SAY.house(f, a, b, x)), CALC.house(f, a, b, x)),
  ratification: (n, y) => (seen.push(() => SAY.ratification(n, y)), CALC.ratification(n, y)),
  succession: (f, p, e) => { const q = CALC.succession(f, p, e); seen.push(() => SAY.succession(f, p), () => SAY.succession(f, q)); return q; },
  entrenchment: (s, c, st) => { const r = CALC.entrenchment(s, c, st); seen.push(() => SAY.entrenchment(c, null), () => SAY.entrenchment(r.c, r)); return r; },
  presentment: (f, i) => (seen.push(() => SAY.presentment(f, i)), CALC.presentment(f, i)),
  compensation: (f, i) => (seen.push(() => SAY.compensation(f, i)), CALC.compensation(f, i)),
  whole: CALC.whole,
};
const MORE = () => {
  const t = facts.tenure, e = facts.electors, u = facts.succession;
  [0, 1, 1460].forEach(d => CALC_.tenure(t, d));
  CALC_.electors(e, 1, 537); [[1, 0, 49], [25, 25, 25]].forEach(([a, b, x]) => CALC_.house(e, a, b, x));
  [[50, 51], [1, 1], [1, 0], [1, 2]].forEach(([n, y]) => CALC_.ratification(n, y));
  CALC_.succession(u, { phase: 'answer', day: 0 }, 'dayPasses');
};

// 1. tenure: exactly two years leaves two elections (10 years); one day more leaves one (6 years and one day)
let f = facts.tenure, a = CALC_.tenure(f, 730), b = CALC_.tenure(f, 731);
check(a.elections === 2 && a.total === 3650, `tenure 730 days: ${a.elections} elections, ${a.total} days`);
check(b.elections === 1 && b.total === 2191, `tenure 731 days: ${b.elections} election, ${b.total} days`);

// 2. electors: 269-269 goes to the House, 270 is elected; in the House 25 States do not choose, 26 do
f = facts.electors;
a = CALC_.electors(f, 269, 269); b = CALC_.electors(f, 270, 268);
check(a.majority === 270 && a.outcome === 'house' && b.outcome === 'A', `electors 269-269: ${a.outcome}; 270-268: ${b.outcome}; majority ${a.majority}`);
check(CALC_.electors(f, 269, 268).outcome === 'invalid', 'electors 269-268: not a count of 538');
a = CALC_.house(f, 25, 25, 0); b = CALC_.house(f, 26, 24, 0);
check(a.need === 26 && a.outcome === 'none' && b.outcome === 'A', `house 25-25: ${a.outcome}; 26-24: ${b.outcome}; need ${a.need}`);
// the quorum (Elections.house_50): members from 34 States; 16 absent leave 34, 17 absent leave 33 and stop the vote
a = CALC_.house(f, 26, 0, 16); b = CALC_.house(f, 26, 0, 17);
check(a.quorum === 34 && a.present === 34 && a.outcome === 'A' && b.present === 33 && b.outcome === 'noquorum',
  `house 26-0 with 16 absent: ${a.outcome}; with 17 absent: ${b.outcome}; quorum ${a.quorum}`);
check(CALC_.house(f, 26, 0, 24).outcome === 'noquorum', 'house 26-0 with the other 24 absent: no quorum, no choice');
check(CALC_.house(f, 25, 0, 16).outcome === 'none', 'house 25-0 with 34 present: 26 is a majority of all the States, absent States do not lower it');
check(CALC_.house(f, 26, 9, 16).outcome === 'invalid' && CALC_.house(f, 0, 0, 51).outcome === 'invalid', 'house: votes of absent States, or more than 50 absent, are not a count');

// 3. ratification: of 50 States 37 is not enough and 38 is; 13 that do not ratify block, 12 do not
a = CALC_.ratification(50, 37); b = CALC_.ratification(50, 38);
check(!a.ratified && b.ratified && a.leastYes === 38 && a.leastBlock === 13, `ratification 37: ${a.ratified}, 38: ${b.ratified}; least yes ${a.leastYes}, least block ${a.leastBlock}`);
check(!CALC_.ratification(50, 50 - 13).ratified && CALC_.ratification(50, 50 - 12).ratified, 'ratification: 13 States block, 12 do not');

// 4. succession: four ends of days leave the answer in time, the fifth returns the powers;
//    an answer starts the Congress clock, 21 ends of days keep it, the 22nd returns the powers
f = facts.succession;
const run = (p, es) => es.reduce((q, e) => CALC_.succession(f, q, e), p);
const days = n => Array(n).fill('dayPasses');
const start = { phase: 'answer', day: 0 };
a = run(start, days(4)); b = run(start, days(5));
check(a.phase === 'answer' && a.day === 4 && b.phase === 'normal', `succession 4 days: ${a.phase} ${a.day}; 5 days: ${b.phase}`);
a = run(start, [...days(4), 'othersDeclare']);
check(a.phase === 'congress' && a.day === 0, `succession: an answer after 4 days: ${a.phase} ${a.day}`);
a = run(start, [...days(4), 'othersDeclare', ...days(21)]); b = run(start, [...days(4), 'othersDeclare', ...days(22)]);
check(a.phase === 'congress' && a.day === 21 && b.phase === 'normal', `succession Congress 21 days: ${a.phase} ${a.day}; 22 days: ${b.phase}`);
check(run(start, ['othersDeclare', 'voteYes']).phase === 'others' && run(start, ['othersDeclare', 'voteNo']).phase === 'normal', 'succession: the vote of Congress');

// 5. entrenchment: words alone falls in two steps (equal suffrage stands after the first); self-protecting stands
const whole = CALC_.whole();
check(Object.keys(whole).length === 5 && Object.keys(whole).length === facts.entrenchment.features, `entrenchment: ${Object.keys(whole).length} features`);
let s1 = CALC_.entrenchment(false, whole, 'first'), s2 = CALC_.entrenchment(false, s1.c, 'second');
check(s1.lawful && !s1.c.provisos && s1.c.equalSuffrage && s2.lawful && Object.values(s2.c).every(v => !v) && !s2.stands,
  'entrenchment, words alone: the first step keeps equal suffrage, the second reaches ruin, the doctrine does not stand');
s1 = CALC_.entrenchment(true, whole, 'first'); s2 = CALC_.entrenchment(true, s1.c, 'second');
check(!s1.lawful && s1.blocked.join() === 'provisos' && !s2.lawful && Object.values(s2.c).every(v => v) && s2.stands,
  'entrenchment, self-protecting: both steps are blocked, every feature stands');
check(!CALC_.entrenchment(false, whole, 'second').lawful, 'entrenchment, words alone: the second step first is blocked');

// 6. presentment: on each weekday the window ends on the day on which the count (Sundays excepted) reaches ten:
//    11 calendar days after a Sunday, Monday or Tuesday, 12 after a Wednesday to a Saturday
f = facts.presentment;
const WEEK = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const DAYS = [11, 11, 11, 12, 12, 12, 12], LAST = ['Thursday', 'Friday', 'Saturday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday'];
const counted = (i, n) => Array.from({ length: n }, (_, k) => (i + k + 1) % 7).filter(d => d !== 0).length;
check(f.weekdays.join() === WEEK.join(), 'presentment: the seven weekdays from Sunday');
WEEK.forEach((w, i) => {
  a = CALC_.presentment(f, i);
  check(a.presented === w && a.days === DAYS[i] && a.last === LAST[i] && counted(i, a.days - 1) === 9 && counted(i, a.days) === 10,
    `presentment on a ${w}: the window ends ${a.days} calendar days later, a ${a.last}`);
});

// 7. compensation: three laws that vary the compensation, enacted at checkpoints 0, 1 and 2, and one election at 3;
//    with the effect at 2 none clears, at 3 (the election itself counts) or at 4 all three clear
f = facts.compensation;
check(f.enactments.join() === '0,1,2' && f.election === 3 && f.effect_points.join() === '2,3,4', 'compensation: laws at 0, 1 and 2, the election at 3, effects at 2, 3 and 4');
[0, 3, 3].forEach((n, i) => {
  a = CALC_.compensation(f, i);
  check(a.effect === [2, 3, 4][i] && a.clear === n && a.clear === f.clear_counts[i], `compensation with the effect at ${a.effect}: ${a.clear} of 3 laws clear`);
});
if (texts) {
  MORE();
  if (failed) { console.error('the checks of the calculators fail: run without --texts'); process.exit(1); }
  console.log(JSON.stringify([...new Set(seen.map(say => say()))]));
  process.exit(0);
}
done();
