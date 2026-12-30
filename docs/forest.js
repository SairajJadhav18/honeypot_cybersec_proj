/* Forest theme, parallax, guided tour and scripted chat for every page.
   Privacy rules this file keeps (pipeline/check_privacy_label.py tests them):
   - the only thing stored is your day/night choice, in session storage under the key 'forest-theme': it lives in this tab
     only and the browser deletes it when the tab closes. No cookies, no local storage, nothing sent anywhere.
   - nothing is sent anywhere: the chat is a list of written answers matched by keywords in your browser
   - it never fetches from another website (links in chat answers are plain links you may click)
   Lesson: lessons/17-forest-theme-tour-and-chat.md */
(() => {
'use strict';
const root = document.documentElement;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const page = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
const q = new URLSearchParams(location.search);

/* ================= theme: day forest = light, night forest = dark ================= */
const THEME_IDS = {day: 'light', night: 'dark'};
const KEY = 'forest-theme';   // the one session-storage key this site uses (the checker enforces that)
const saved = () => { try { return sessionStorage.getItem(KEY); } catch (e) { return null; } };
const save = t => { try { sessionStorage.setItem(KEY, t === 'dark' ? 'night' : 'day'); } catch (e) { /* storage blocked: the page address still carries the choice */ } };
let theme = q.get('theme') === 'night' ? 'dark' : q.get('theme') === 'day' ? 'light'
  : saved() === 'night' ? 'dark' : saved() === 'day' ? 'light'
  : matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
root.setAttribute('data-theme', theme);   // set before the page paints, so there is no flash

const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const el = (tag, attrs = {}, html = '') => { const e = document.createElement(tag); for (const k in attrs) e.setAttribute(k, attrs[k]); e.innerHTML = html; return e; };

function carryTheme() {   // keep the choice when you follow a link to another page of this site
  const t = theme === 'dark' ? 'night' : 'day';
  for (const a of document.querySelectorAll('a[href]')) {
    const h = a.getAttribute('href');
    if (!/^[\w-]+\.html(#.*)?$/.test(h)) continue;
    const u = new URL(h, location.href); u.searchParams.set('theme', t);
    a.setAttribute('href', u.pathname.split('/').pop() + u.search + u.hash);
  }
  const u = new URL(location.href); u.searchParams.set('theme', t); history.replaceState(null, '', u);
}
function setTheme(t) {
  theme = t; root.setAttribute('data-theme', t); save(t);
  for (const b of document.querySelectorAll('.fx-theme button')) b.setAttribute('aria-pressed', b.dataset.t === t);
  carryTheme();
}

/* ================= parallax forest ================= */
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function pines(seed, count, minH, maxH, wRatio) {          // pine trees on a 1600x600 canvas: returns [body path, shaded-side path]
  const r = rng(seed); let d = '', sh = '';
  for (let i = 0; i < count; i++) {
    const x = (i + r() * .9) * (1700 / count) - 50, h = minH + r() * (maxH - minH), w = h * wRatio, tiers = 6, lean = (r() - .5) * h * .04;
    d += `M${x - w * .035},600V${600 - h * .14}H${x + w * .035}V600Z`;                  // trunk
    for (let t = 0; t < tiers; t++) {
      const top = 600 - h + t * h * .15, bot = 600 - h * .12 - (tiers - 1 - t) * h * .13, half = w * (.2 + t * .15) / 2, mid = (top + bot) / 2, tx = x + lean * (1 - t / tiers);
      d += `M${tx},${top}L${tx + half * .55},${mid}L${tx + half},${bot}L${tx + half * .3},${bot - h * .02}L${tx - half * .3},${bot - h * .02}L${tx - half},${bot}L${tx - half * .55},${mid}Z`;  // drooping, notched tier
      sh += `M${tx},${top}L${tx + half * .55},${mid}L${tx + half},${bot}L${tx + half * .3},${bot - h * .02}L${tx},${bot - h * .02}Z`;   // right half in shade
    }
  }
  return [d, sh];
}
function broadleaf(seed, count, minH, maxH) {              // round-crowned trees with trunks, for variety among the pines
  const r = rng(seed); let d = '', sh = '';
  for (let i = 0; i < count; i++) {
    const x = (i + r() * .8) * (1700 / count) - 50, h = minH + r() * (maxH - minH), cr = h * .3, cy = 600 - h * .62;
    d += `M${x - h * .03},600V${cy}H${x + h * .03}V600Z`;
    for (const [dx, dy, k] of [[0, 0, 1], [-.7, .35, .75], [.7, .3, .8], [-.2, -.55, .7], [.35, -.45, .6]]) {
      const rr = cr * k, cx = x + dx * cr, cyy = cy + dy * cr;
      d += `M${cx - rr},${cyy}a${rr},${rr} 0 1,0 ${2 * rr},0a${rr},${rr} 0 1,0 ${-2 * rr},0Z`;
      sh += `M${cx},${cyy - rr}a${rr},${rr} 0 0,1 0,${2 * rr}a${rr * .5},${rr} 0 0,0 0,${-2 * rr}Z`;
    }
  }
  return [d, sh];
}
function grass(seed, count, minH, maxH) {                   // foreground blades and ferns
  const r = rng(seed); let d = '';
  for (let i = 0; i < count; i++) {
    const x = r() * 1700 - 50, h = minH + r() * (maxH - minH), lean = (r() - .5) * h * .9;
    if (r() < .22) { for (let k = -3; k <= 3; k++) d += `M${x},600Q${x + k * h * .12},${600 - h * .7} ${x + k * h * .3},${600 - h * (.8 - Math.abs(k) * .12)}Q${x + k * h * .16},${600 - h * .45} ${x + 6},600Z`; }   // fern fan
    else d += `M${x - 5},600Q${x + lean * .3},${600 - h * .6} ${x + lean},${600 - h}Q${x + lean * .5 + 4},${600 - h * .5} ${x + 5},600Z`;
  }
  return [d, ''];
}
function ridge(seed, base, amp, jag = 1) {                  // far mountains / rolling hills
  const r = rng(seed), p = [r() * 6, r() * 6, r() * 6]; let d = `M0,600V${base}`;
  for (let x = 0; x <= 1600; x += 16) d += `L${x},${base - amp * (Math.sin(x / 210 + p[0]) * .5 + Math.abs(Math.sin(x / 120 + p[1])) * .3 * jag + Math.sin(x / 47 + p[2]) * .12 * jag + .5)}`;
  return [d + 'V600Z', ''];
}
const join = (...ps) => [ps.map(p => p[0]).join(''), ps.map(p => p[1]).join('')];
const LAYERS = [   // [colour var, travel px over the whole page, height vh, [body, shade] paths, mist after layer?]
  ['--f0', 20, 66, () => ridge(14, 300, 240, 1.6), 1],
  ['--f1', 45, 58, () => ridge(3, 360, 170), 0],
  ['--f2', 90, 56, () => join(pines(11, 54, 80, 170, .6), ridge(5, 540, 60)), 1],
  ['--f3', 160, 62, () => join(broadleaf(41, 8, 130, 230), pines(23, 24, 170, 320, .55), ridge(8, 560, 40)), 1],
  ['--f4', 270, 78, () => pines(37, 11, 320, 540, .52), 0],
  ['--f5', 400, 34, () => grass(77, 90, 40, 150), 0],
];
let layers = [];
function buildForest() {
  const f = el('div', {id: 'forest', 'aria-hidden': 'true'});
  const r = rng(99);
  f.append(el('div', {class: 'orb'}));
  const stars = el('div', {class: 'stars'});
  for (let i = 0; i < 70; i++) stars.append(el('i', {style: `left:${r() * 100}%;top:${r() * 100}%;animation-delay:${r() * 4}s`}));
  f.append(stars);
  for (let i = 0; i < 4; i++) f.append(el('div', {class: 'cloud', style: `top:${6 + r() * 26}%;animation-delay:-${r() * 120}s;animation-duration:${90 + r() * 80}s;transform:scale(${.7 + r()})`}));
  f.append(el('div', {class: 'rays'}));
  for (const [c, travel, vh, path, mist] of LAYERS) {
    const [body, shade] = path();
    const d = el('div', {class: 'fl', style: `--c:var(${c});--r:${travel};--h:${vh}vh`},
      `<svg viewBox="0 0 1600 600" preserveAspectRatio="xMidYMax slice"><path d="${body}"/>${shade ? `<path class="sh" d="${shade}"/>` : ''}</svg>`);
    f.append(d); layers.push([d, travel]);
    if (mist) { const m = el('div', {class: 'mist'}); f.append(m); layers.push([m, travel * .9]); }
  }
  for (let i = 0; i < 22; i++) f.append(el('div', {class: 'fx', style: `left:${r() * 100}%;top:${45 + r() * 50}%;animation-delay:-${r() * 14}s;animation-duration:${10 + r() * 10}s`}));
  document.body.prepend(f);
  let ticking = false;
  const move = () => {
    ticking = false;
    const max = Math.max(1, document.documentElement.scrollHeight - innerHeight), p = Math.min(1, Math.max(0, scrollY / max));
    for (const [d, travel] of layers) d.style.transform = `translate3d(${(-p * travel * .12).toFixed(1)}px,${(-p * travel).toFixed(1)}px,0)`;
    f.firstChild.style.transform = `translateY(${(p * 60).toFixed(1)}px)`;   // sun and moon sink slowly as you read
  };
  if (!still) addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(move); } }, {passive: true});
  addEventListener('resize', move); move();
}

/* ================= theme switch (top right) ================= */
function buildSwitch() {
  const sun = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
  const moon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/></svg>';
  const s = el('div', {class: 'fx-theme', role: 'group', 'aria-label': 'Forest theme'},
    `<button data-t="light" aria-pressed="${theme === 'light'}">${sun}<span>Day forest</span></button><button data-t="dark" aria-pressed="${theme === 'dark'}">${moon}<span>Night forest</span></button>`);
  s.addEventListener('click', e => { const b = e.target.closest('button'); if (b) setTheme(b.dataset.t); });
  document.body.append(s);
}

/* ================= guided tour ================= */
const H = text => [...document.querySelectorAll('h1,h2,h3')].find(h => h.textContent.includes(text));
const TOURS = {
  index: {next: ['report.html', 'the threat report'], steps: [
    ['h1', 'Welcome', 'This site shows what real attackers do after breaking into a server, plus a privacy label and research that sit beside it. Use Next, or the arrow keys, to walk through it.'],
    ['.fx-theme', 'Pick your forest', 'Switch between a day forest and a night forest here, top right. Scroll the page and the trees move at different speeds, which is called parallax.'],
    ['.kpis', 'The headline numbers', 'Sessions, countries and days captured, plus how many sessions planted a backdoor key or downloaded malware.'],
    ['#insights h2', 'Four findings', 'What an analyst would tell a security team, each with a "so what" you can act on.'],
    ['#where h2', 'Globe and attack replay', 'Drag the globe to spin it, switch to the flat map, and press Play to replay captured sessions in time order.'],
    ['#when h2', 'Attacks over time', 'Sessions per week. The gridlines make bars easy to compare, and there is no quiet period: bots scan around the clock.'],
    ['#what h2', 'What attackers did', 'Every session sorted by behaviour, from looking around to planting a backdoor, plus the software the bots used.'],
    ['#commands h2', 'Commands, explained', 'The most common commands typed into the honeypot, each with a plain-words meaning.'],
    ['#replay h2', 'Watch one attack', 'Pick a session and press Play. Each command appears with the MITRE ATT&CK technique it maps to.'],
    ['#mitre h2', 'MITRE ATT&CK', 'The shared catalogue of attacker techniques that defenders use to compare attacks.'],
    ['#research h2', 'The research behind it', 'Four IEEE papers that shaped the project, and how each shows up here.'],
    ['#lab h2', 'My own honeypot', 'Results from the fake SSH and web servers I wrote, tested only against my own machine.'],
    ['#how h2', 'How it works', 'Decoy services, structured logs, a data pipeline, and this static dashboard.'],
    ['#privacy h2', 'The privacy side', 'A honeypot records strangers, so it has a privacy label and research behind it. Both pages are linked here.'],
    ['.fx-chatbtn', 'Questions?', 'Open the guide chat any time. It answers common questions about this site. It is scripted, not AI, and nothing you type leaves your browser.'],
  ]},
  report: {next: ['privacy-label.html', 'the privacy label'], steps: [
    ['h1', 'The threat report', 'The same data written the way a security operations team would: a bottom line first, then evidence.'],
    ['.bluf', 'Bottom line', 'A busy reader gets the conclusion in two sentences.'],
    [() => H('Key findings'), 'Key findings', 'Each finding names what happened and how sure we are.'],
    [() => H('Recommendations'), 'Recommendations', 'What a defender should actually do. This page is also made to print on one A4 sheet.'],
  ]},
  'privacy-label': {next: ['research.html', 'the research'], steps: [
    ['h1', 'A privacy label for a honeypot', 'It says what the honeypot records about attackers and what reaches this website, in plain words.'],
    ['#glance h2', 'At a glance', 'The five-second version. Red marks sensitive data.'],
    ['#details h2', 'Full label', 'Every data type with an example, why it is collected, and whether it is published.'],
    ['#questions h2', 'Questions', 'Short answers for people who want more than the summary but less than the table.'],
    ['#verified h2', 'Is it true?', 'A script tests each claim against the files this site publishes, so the label cannot quietly drift from the truth.'],
    ['#design h2', 'Why it looks like this', 'Each design choice traces back to a finding in the research.'],
  ]},
  research: {next: null, steps: [
    ['h1', 'The research', 'A literature review: do app privacy labels help people decide, or give a false sense of trust?'],
    ['#findings h2', 'What studies found', 'People misread labels, over-trust them, or skip them.'],
    ['#people h2', 'Two kinds of users', 'Privacy-conscious and convenience-driven readers need different things.'],
    ['#fixes h2', 'What would help', 'Plain language, visual cues, layered detail and verified claims.'],
    ['#poster h2', 'The poster', 'The course poster summarising the work.'],
    ['#connect h2', 'Link to the honeypot', 'How these fixes were applied to the honeypot privacy label. That is the end of the tour. Thanks for reading!'],
  ]},
};
let tour = null, tIdx = 0, tbar = null, hl = null;
const tdef = TOURS[page];
function buildTourBar() {
  tbar = el('div', {class: 'fx-tour', 'aria-label': 'Site tour', hidden: ''},
    `<div class="bar"><i></i></div><div class="in"><div class="txt" aria-live="polite"><small></small><b></b><p></p></div>
     <div class="btns"><button class="fx-btn" data-a="back">Back</button><button class="fx-btn primary" data-a="next">Next</button><button class="fx-btn" data-a="end">End tour</button></div></div>`);
  tbar.addEventListener('click', e => {
    const a = e.target.closest('button')?.dataset.a; if (!a) return;
    if (a === 'back') showStep(tIdx - 1); else if (a === 'next') (tIdx >= tour.length - 1 ? finish() : showStep(tIdx + 1)); else endTour();
  });
  document.body.append(tbar);
}
function resolve(s) { const t = typeof s === 'function' ? s() : document.querySelector(s); return t || null; }
function startTour() {
  if (!tdef) return;
  tour = tdef.steps.filter(s => resolve(s[0])); tIdx = 0;
  document.body.classList.add('tour-on'); tbar.hidden = false;
  document.querySelector('.fx-invite').hidden = true;
  requestAnimationFrame(() => { document.body.style.setProperty('--tourh', tbar.offsetHeight + 'px'); });
  showStep(0);
}
function showStep(i) {
  if (!tour || i < 0 || i >= tour.length) return;
  tIdx = i; const [sel, title, text] = tour[i], t = resolve(sel);
  hl?.classList.remove('tour-hl'); hl = t; t.classList.add('tour-hl');
  t.scrollIntoView({block: t.matches('.fx-theme,.fx-chatbtn') ? 'nearest' : 'start', behavior: still ? 'auto' : 'smooth'});
  const last = i === tour.length - 1;
  tbar.querySelector('small').textContent = `Step ${i + 1} of ${tour.length}`;
  tbar.querySelector('b').textContent = title; tbar.querySelector('p').textContent = text;
  tbar.querySelector('[data-a=back]').disabled = i === 0;
  tbar.querySelector('[data-a=next]').textContent = !last ? 'Next' : tdef.next ? `Continue to ${tdef.next[1]}` : 'Finish';
  tbar.querySelector('.bar i').style.width = `${100 * (i + 1) / tour.length}%`;
  document.body.style.setProperty('--tourh', tbar.offsetHeight + 'px');
}
function finish() {
  if (tdef.next) { const u = new URL(tdef.next[0], location.href); u.searchParams.set('theme', theme === 'dark' ? 'night' : 'day'); u.searchParams.set('tour', '1'); location.href = u; }
  else endTour();
}
function endTour() {
  hl?.classList.remove('tour-hl'); hl = null; tour = null; tbar.hidden = true; document.body.classList.remove('tour-on');
}
function buildTourEntry() {
  buildTourBar();
  const pill = el('button', {class: 'fx-pill', type: 'button'}, 'Take the tour');
  pill.addEventListener('click', startTour);
  document.body.append(pill);
  const inv = el('div', {class: 'fx-invite', role: 'region', 'aria-label': 'Tour invitation', hidden: ''},
    `<p><b>New here?</b> A one-minute guided tour walks you through this site, section by section.</p><div class="btns"><button class="fx-btn primary" data-a="go">Start tour</button><button class="fx-btn" data-a="no">No thanks</button></div>`);
  inv.addEventListener('click', e => { const a = e.target.closest('button')?.dataset.a; if (a === 'go') startTour(); if (a) inv.hidden = true; });
  document.body.append(inv);
  if (q.get('tour') === '1') setTimeout(startTour, 300);
  addEventListener('keydown', e => {
    if (!tour || /INPUT|TEXTAREA/.test(document.activeElement?.tagName)) return;
    if (e.key === 'ArrowRight') { tIdx >= tour.length - 1 ? finish() : showStep(tIdx + 1); }
    else if (e.key === 'ArrowLeft') showStep(tIdx - 1);
    else if (e.key === 'Escape') endTour();
  });
  addEventListener('resize', () => { if (tour) document.body.style.setProperty('--tourh', tbar.offsetHeight + 'px'); });
}

/* ================= scripted chat: written answers, matched by keywords, no AI, no network use for your words ================= */
let D = null;   // the dashboard's own data file, read from this same site the first time chat opens
const ctry = () => D ? D.countries.slice(0, 3).map(c => `${esc(c.name)} (${c.n})`).join(', ') : 'see the map';
const KB = [
  {q: 'What is a honeypot?', k: ['honeypot', 'what is', 'decoy', 'trap', 'bait'],
   a: () => '<p>A honeypot is a decoy computer that exists only to be attacked. Nothing legitimate should ever touch it, so every connection is suspicious, and defenders get to study attackers without putting real systems at risk.</p>'},
  {q: 'What is this website about?', k: ['about', 'site', 'website', 'project', 'purpose', 'overview', 'this'],
   a: () => '<p>It shows what attackers do in the first seconds after breaking into a server. It combines real captured attacks, a honeypot I built myself, a threat report, a privacy label for the honeypot, and linked research on app privacy labels.</p>'},
  {q: 'Where does the attack data come from?', k: ['data', 'source', 'dataset', 'where', 'come', 'real', 'hugging'],
   a: () => `<p>${D ? D.kpis.sessions : '611'} real attacker sessions from a public Cowrie honeypot dataset on Hugging Face (<a href="https://huggingface.co/datasets/elsiddik/cowrie-honeypot-ai-sample">elsiddik</a>, CC BY 4.0). The publisher removed IP addresses, credentials and malware before release.</p><p>My own honeypot has only ever been attacked by my own test script.</p>`},
  {q: 'How many attacks and countries are there?', k: ['how many', 'sessions', 'countries', 'number', 'count', 'total', 'days'],
   a: () => D ? `<p>${D.kpis.sessions} sessions from ${D.kpis.countries} countries over ${D.kpis.days} days. The top three countries are ${ctry()}.</p><p>Country is only where the attacking IP address is registered, not who is behind it.</p>` : '<p>See the numbers at the top of the dashboard.</p>',
   go: ['index.html#where', 'Open the map']},
  {q: 'What are the main findings?', k: ['finding', 'insight', 'result', 'learn', 'discover', 'conclusion', 'botnet'],
   a: () => D ? '<p>' + D.insights.map(f => `<b>${esc(f.big)}</b> ${esc(f.title)}`).join('<br>') + '</p>' : '<p>See the four findings section.</p>', go: ['index.html#insights', 'Read the findings']},
  {q: 'Can I trust the country data?', k: ['trust', 'accurate', 'accuracy', 'geolocation', 'vpn', 'blame', 'which country', 'reliable', 'limits', 'limitation', 'attribution', 'proxy'],
   a: () => `<p>Only partly. A country here is where an attacking IP address is registered, not who is behind it: attackers use rented servers, VPNs and hacked machines.</p><p>It is also a sample of ${D ? D.kpis.sessions : '611'} sessions, not a measure of global attacks.</p><p>So defenders should block by behaviour (client fingerprint, commands), not by country.</p>`, go: ['index.html#where', 'Read the limits of geolocation']},
  {q: 'How do I use the globe?', k: ['globe', 'map', 'spin', 'drag', 'rotate', 'flat', '3d'],
   a: () => '<p>Drag the globe to spin it, hover a country for its count, or switch to the flat map. Press Play beside it to replay all captured sessions in time order; each one pings its country.</p>', go: ['index.html#where', 'Go to the globe']},
  {q: 'What is MITRE ATT&CK?', k: ['mitre', 'att&ck', 'attck', 'technique', 'tactic', 't1078'],
   a: () => '<p>MITRE ATT&amp;CK is a public catalogue of attacker techniques with shared IDs, such as T1078 Valid Accounts. Mapping what the bots did to it lets defenders compare attacks and choose detections.</p>', go: ['index.html#mitre', 'See the techniques']},
  {q: 'What commands did attackers run?', k: ['command', 'commands', 'typed', 'shell', 'ssh key', 'backdoor', 'wget', 'malware'],
   a: () => D ? `<p>The most common (${D.commands[0].n} sessions) was: <code>${esc(D.commands[0].cmd.slice(0, 60))}</code>. ${esc(D.commands[0].help)}</p><p>The full table explains each one in plain words.</p>` : '<p>See the commands table.</p>', go: ['index.html#commands', 'See all commands']},
  {q: 'Can I watch an attack step by step?', k: ['replay', 'watch', 'step', 'session', 'play', 'terminal'],
   a: () => '<p>Yes. In the replay section pick one of three real sessions and press Play. Each command appears with the ATT&amp;CK technique I mapped it to. Secrets were already redacted by the dataset publisher.</p>', go: ['index.html#replay', 'Open the replay']},
  {q: 'Were these people or bots?', k: ['bot', 'bots', 'people', 'human', 'automated', 'who'],
   a: () => '<p>Almost all bots. They announce scripting-library client names, run the same fixed command sequence, and arrive around the clock. One toolkit alone planted most of the SSH-key backdoors.</p>', go: ['index.html#what', 'See what they did']},
  {q: 'Is it safe and legal?', k: ['safe', 'legal', 'security', 'danger', 'risk', 'isolated', 'docker', 'harm'],
   a: () => '<p>My honeypot runs in a locked-down Docker container (non-root, read-only, no extra Linux capabilities), is bound to my own computer only, and never runs attacker commands. The attack simulator refuses any target except my own machine.</p>', go: ['index.html#safety', 'Read the safety notes']},
  {q: 'What does the privacy label say?', k: ['privacy', 'label', 'collect', 'record', 'ip address', 'password', 'personal', 'gdpr'],
   a: () => '<p>The honeypot records IP addresses, usernames, passwords and commands, but this site publishes only counts, countries, masked IPs and well-known default passwords. A script checks every claim against the published files.</p>', go: ['privacy-label.html', 'Open the privacy label']},
  {q: 'Does this site track or store anything about me?', k: ['track', 'cookie', 'cookies', 'analytics', 'store', 'stored', 'tracking', 'spy', 'my data', 'you collect'],
   a: () => '<p>No cookies, no analytics, nothing loaded from other sites. Your day or night choice is remembered for this browser tab only (in session storage, which the browser clears when you close the tab), and also travels in the page address. This chat runs entirely in your browser and what you type is never sent anywhere.</p>', go: ['privacy-label.html#glance', 'See the label']},
  {q: 'What research is behind this?', k: ['research', 'paper', 'ieee', 'study', 'literature', 'poster', 'cowrie', 'spitzner'],
   a: () => '<p>Two things: four IEEE honeypot papers (shown on the dashboard) and my usable-privacy research on why people misread app privacy labels. The second drove the design of the honeypot label.</p>', go: ['research.html', 'Open the research page']},
  {q: 'How was it built?', k: ['built', 'build', 'tech', 'python', 'd3', 'stack', 'made', 'tools', 'how does', 'architecture', 'pipeline'],
   a: () => '<p>Python (a paramiko SSH honeypot and a web login honeypot), optional Cowrie, Docker, a Python pipeline that anonymises and summarises logs into one JSON file, and a static D3 dashboard hosted for free. No server code runs when you visit.</p>', go: ['index.html#how', 'See how it works']},
  {q: 'Can I run it myself?', k: ['run', 'install', 'clone', 'github', 'code', 'source', 'repo', 'download'],
   a: () => '<p>Yes. The code and a lesson for every step are on <a href="https://github.com/SairajJadhav18/honeypot_cybersec_proj">GitHub</a>. You need Python 3.10+ and Docker; the README has the commands.</p>'},
  {q: 'How do the tour and themes work?', k: ['tour', 'theme', 'day', 'night', 'dark', 'light', 'forest', 'parallax', 'guide', 'help'],
   a: () => '<p>Use the Day forest and Night forest switch at the top right, and the Take the tour button at bottom left for a step-by-step walk through the pages. Scroll to see the trees move at different speeds.</p>'},
  {q: 'Who made this?', k: ['who', 'author', 'made by', 'creator', 'contact', 'sairaj', 'student'],
   a: () => '<p>Built by <a href="https://github.com/SairajJadhav18">SairajJadhav18</a> as a cybersecurity portfolio project, with the privacy-label research from a Dalhousie usable security and privacy course.</p>'},
];
const norm = s => s.toLowerCase().replace(/[^a-z0-9&+ ]/g, ' ');
function answer(text) {
  const t = ' ' + norm(text) + ' ';
  let best = null, score = 0;
  for (const e of KB) { let s = e.q.toLowerCase() === text.toLowerCase().trim() ? 99 : 0; for (const k of e.k) if (t.includes(' ' + k + ' ') || (k.length > 4 && t.includes(k))) s += k.includes(' ') ? 2 : 1; if (s > score) { best = e; score = s; } }
  return score ? best : null;
}
function buildChat() {
  const btn = el('button', {class: 'fx-chatbtn', type: 'button', 'aria-expanded': 'false', 'aria-controls': 'fx-chat'},
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>Ask the guide');
  const box = el('div', {class: 'fx-chat', id: 'fx-chat', role: 'dialog', 'aria-label': 'Site guide chat', hidden: ''},
    `<header><div><b>Site guide</b><small>Scripted answers about this site. Not AI. Nothing you type leaves your browser.</small></div><button type="button" aria-label="Close chat">×</button></header>
     <div class="fx-log" role="log" aria-live="polite"></div><div class="fx-chips"></div>
     <form class="fx-form"><input type="text" aria-label="Type a question" placeholder="Type a question…" maxlength="120" autocomplete="off"><button class="fx-btn primary" type="submit">Ask</button></form>`);
  const log = box.querySelector('.fx-log'), chips = box.querySelector('.fx-chips'), input = box.querySelector('input');
  const say = (who, html) => { log.append(el('div', {class: 'fx-msg ' + who}, html)); log.scrollTop = log.scrollHeight; };
  const ask = text => {
    say('me', esc(text));
    const e = answer(text);
    if (!e) { say('bot', '<p>I only know what is on this site, and I could not match that. Try one of the questions below.</p>'); return; }
    let html = e.a(); if (e.go) { const [href, label] = e.go; const u = href.startsWith(page + '.html') ? href.slice(page.length + 5) : href; html += `<p><a href="${u}">${esc(label)} →</a></p>`; }
    say('bot', html); if (e.go && e.go[0].startsWith(page + '.html#')) carryTheme();
  };
  for (const e of KB) { const b = el('button', {type: 'button'}, esc(e.q)); b.addEventListener('click', () => ask(e.q)); chips.append(b); }
  box.querySelector('form').addEventListener('submit', ev => { ev.preventDefault(); const v = input.value.trim(); if (v) { ask(v); input.value = ''; } });
  const open = on => {
    box.hidden = !on; btn.setAttribute('aria-expanded', on);
    if (on) {
      if (!log.children.length) say('bot', '<p>Hi! I can answer common questions about this site. Pick one below or type your own.</p>');
      if (!D) fetch('data/summary.json').then(r => r.ok ? r.json() : null).then(j => { D = j; }).catch(() => {});
      input.focus();
    } else btn.focus();
  };
  btn.addEventListener('click', () => open(box.hidden));
  box.querySelector('header button').addEventListener('click', () => open(false));
  box.addEventListener('keydown', e => { if (e.key === 'Escape') open(false); });
  document.body.append(btn, box);
  carryTheme();
}

function init() {
  document.body.classList.add('p-' + page);
  buildForest(); buildSwitch(); buildTourEntry(); buildChat(); carryTheme();
}
document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();

/* ================= back / forward buttons: use the browser's own history, store and send nothing ================= */
const buildHistory = () => {
  const bar = document.createElement('div');
  bar.className = 'fx-hist';
  bar.setAttribute('role', 'group');
  bar.setAttribute('aria-label', 'Page history');
  for (const [label, text, go] of [['Go back', '\u2039 Back', () => history.back()], ['Go forward', 'Forward \u203a', () => history.forward()]]) {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = text; b.setAttribute('aria-label', label);
    b.addEventListener('click', go);
    bar.appendChild(b);
  }
  document.body.appendChild(bar);
};
document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', buildHistory) : buildHistory();
})();
