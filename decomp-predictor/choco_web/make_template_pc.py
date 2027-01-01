# Derives template_pc.html from the PSX page template.
t=open('choco_web/template.html').read()
def rep(a,b):
    global t
    assert a in t,a; t=t.replace(a,b)
def between(a,b,new):
    global t
    assert a in t,a; i=t.index(a); j=t.index(b,i); t=t[:i]+new+t[j:]
rep('PSX Chocobo Race Predictor</title>','PC Chocobo Race Predictor</title>')
rep('<h1>FF7 PSX Chocobo Race Predictor</h1>','<h1>FF7 PC Chocobo Race Predictor</h1>')
rep('For betting races only, not races where you ride your own chocobo.','For betting races only, on the 1998 PC version. Winner predictions are new: checked against 7 real races. The math setting was picked to fit the first 2. The other 5 were picked in advance: 4 were right (3 with all 6 places), and 1 was wrong, before a fix for data left over from the previous race. C class is untested. Use the Next race button for later races: a later race found only with the form can show the wrong finishing order, because the previous race affects it.')
between('      <label>Hours of play to search','      <label>Prize 1','      <label>When you started the game<input id="when" type="datetime-local" step="1" required></label>\n')
between('      <label>Minutes since','    </div>\n    <button id="go">','''      <label>Search minutes either side<input id="window" type="number" min="1" max="2880" value="10" required></label>
      <label>Race since starting the game<select id="later"><option value="0">First race</option><option value="1">A later race</option></select></label>
''')
between("  const end = Math.round(q.hours","  postMessage({done: true","""  // First race: the generator state is the clock in seconds. Later: some number of draws after it.
  const limit = 200; let found = 0;
  const seconds = [q.time];
  for (let d = 1; d <= q.window * 60; d++) seconds.push(q.time - d, q.time + d);
  const draws = 300000;
  const skip = (s, n) => { for (let i = 0; i < n; i++) s = (Math.imul(s, 214013) + 2531011) >>> 0; return s; };
  for (let i = 0; i < seconds.length && found < limit; i++) {
    for (const late of q.lates) {
      const args = [q.cls, late, q.name, q.speed, q.stamina, ...q.prizes];
      if (!q.later) {
        if (x.scan(seconds[i], 1, ...args)) { postMessage({match: full(seconds[i], seconds[i], 0, q.cls, late)}); found++; }
        continue;
      }
      let at = 600;   // the first race's own setup uses more than this
      while (at < draws && found < limit) {
        const r = x.scanDraws(skip(seconds[i], at), draws - at, ...args) >>> 0;
        if (!r) break;
        at += r - 1;
        postMessage({match: full(skip(seconds[i], at), seconds[i], at, q.cls, late)}); found++; at++;
      }
    }
    if (q.later || i % 200 === 0) postMessage({progress: (i + 1) / seconds.length});
  }
""")
rep("const full = (seed, cls, late) => {","const full = (state, seed, draws, cls, late) => {")
rep("x.card(seed, cls, late);\n  const o","x.card(state, cls, late);\n  const o")
rep("const m = {seed, late,","const m = {seed, draws, late,")
rep("x.race(seed, cls, longc, late)","x.race(state, cls, longc, late, 6)")
rep("WebAssembly.instantiate(bytes)","WebAssembly.instantiate(bytes, {env: {sin: Math.sin, cos: Math.cos}})")
between("const clock = seed","const pair","const clock = seed => new Date(seed * 1000).toLocaleString();\n")
between("  const target = $('mins')","  const n = unique.length;","""  const target = new Date($('when').value).getTime() / 1000;
  unique.sort((a, b) => Math.abs(a.seed - target) - Math.abs(b.seed - target) || a.draws - b.draws);
""")
rep("search more hours","widen the time search")
rep("About ${clock(m.seed)} after power-on","Game started ${clock(m.seed)}${m.draws ? ` · ${m.draws} random draws later` : ''}")
rep("hours: +$('hours').value,","time: Math.floor(new Date($('when').value).getTime() / 1000), window: +$('window').value, later: $('later').value === '1',")
rep("$('stop').addEventListener","""{ const d = new Date(); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); $('when').value = d.toISOString().slice(0, 19); }
$('stop').addEventListener""")
rep('id="window" type="number" min="1"','id="window" type="number" min="0"')
rep('<button id="go">','<p>For a later race: find your first race, then enter its "Game started" time here and set the minutes to 0.</p>\n    <button id="go">')
rep("$('stop').addEventListener","$('later').addEventListener('change', () => { $('window').value = $('later').value === '1' ? 0 : 10; });\n$('stop').addEventListener")
rep(": n === 1 ? 'One match in the searched range.'", ": n === 1 ? ($('later').value === '1' ? 'One match. Check that chocobos #2–6 match your screen before betting.' : 'One match in the searched range.')")
# next race: carry the random generator on from a found race
rep("const m = {seed, draws, late,","const m = {state, cls, seed, draws, late,")
rep("  await load(q.wasm);","  await load(q.wasm);\n  let state0;\n  for (const [k, h] of (q.history || []).entries()) { x.carry(k > 0); state0 = x.next(h.state, h.cls, h.longc, h.late) >>> 0; x.carry(1); }\n  if (q.next) {\n    const n = q.history[q.history.length - 1], state = state0;\n    postMessage({match: {...full(state, n.seed, 0, q.cls, n.late), after: n.longc ? 'long' : 'short', history: q.history}}); postMessage({done: true}); return;\n  }")
rep("if (!q.later) {","if (!q.later && q.from === undefined) {")
rep("let at = 600;","const base = q.from === undefined ? seconds[i] : q.from;\n      let at = 600;")
rep("skip(seconds[i], at), draws - at","skip(base, at), draws - at")
rep("full(skip(seconds[i], at), seconds[i], at","full(skip(base, at), seconds[i], at")
rep("const seconds = [q.time];","const seconds = [q.time];\n  const hist = q.history;\n  if (q.from !== undefined) q.window = 0;")
rep("return box;","if (done) for (const c of m.courses) {\n      const b = document.createElement('button'); b.type = 'button';\n      b.textContent = `Next race (I ran the ${c.label.toLowerCase()})`;\n      b.addEventListener('click', () => start({next: true, history: [...(m.history || []), {state: m.state, cls: m.cls, longc: c.label === 'Long course' ? 1 : 0, late: m.late, seed: m.seed}]}));\n      const s = document.createElement('button'); s.type = 'button';\n      s.textContent = 'I pressed Start: search with the form';\n      s.addEventListener('click', () => { if ($('form').reportValidity()) start({from: m.state, history: [...(m.history || []), {state: m.state, cls: m.cls, longc: c.label === 'Long course' ? 1 : 0, late: m.late, seed: m.seed}]}); });\n      box.append(b, ' '); if (c === m.courses[m.courses.length - 1]) box.append(s);\n    }\n    if (m.after) box.prepend(Object.assign(document.createElement('p'), {textContent: `Next race after the ${m.after} course, if Start was NOT pressed (new and untested: check it matches your screen):`}));\n    return box;")
rep("$('form').addEventListener('submit', e => {\n  e.preventDefault(); finish();","function start(extra) {\n  finish();")
rep("    // class C draws are unaffected by the flag","    ...extra,\n    // class C draws are unaffected by the flag")
rep("[+late]});\n});","[+late]});\n}\n$('form').addEventListener('submit', e => { e.preventDefault(); start(); });")
rep("postMessage({match: full(skip(base, at), seconds[i], at, q.cls, late)})", "postMessage({match: {...full(skip(base, at), seconds[i], at, q.cls, late), history: hist}})")
rep('<form class="box" id="form"', '<div class="box" style="border:2px solid #d98c00"><b>Want the next race called? Don\'t press Start during a race.</b><br>Even after the first two chocobos cross the line (when Start begins to work), let the race finish on its own. Skipping cuts off the other chocobos\' run, which changes what the next race will be. Your bet and winnings are not affected. If you did skip, or fought a battle in between, find the new race with the "I pressed Start: search with the form" button. If you closed the game, search for it as a first race.</div>\n  <form class="box" id="form"')
open('choco_web/template_pc.html','w').write(t)
