// Find the seed (and extra random draws) that produces an observed PC betting screen, then simulate it.
const fs = require('fs');
(async () => {
  const x = (await WebAssembly.instantiate(fs.readFileSync('choco_web/pc.wasm'), {env: {sin: Math.sin, cos: Math.cos}})).instance.exports;
  x.init();
  const {names: N, prizes: P} = JSON.parse(fs.readFileSync('choco_web/pc_text.json'));
  const out = () => Array.from(new Int32Array(x.memory.buffer, x.out(), 33));
  // usage: node find_race.js race.json  {time, cls, name, speed, stamina, name2, speed2, stamina2, prizes}
  const q = JSON.parse(fs.readFileSync(process.argv[2]));
  const now = Date.parse(q.time) / 1000, want = q.prizes;
  const skip = (s, n) => { for (let i = 0; i < n; i++) s = (Math.imul(s, 214013) + 2531011) >>> 0; return s; };
  const matches = [];
  const check = (state, seed, draws) => {
    x.card(state, q.cls, 1); const o = out();
    if (N[o[0]] === q.name && o[1] === q.speed && o[2] === q.stamina && N[o[4]] === q.name2 && o[5] === q.speed2 && o[6] === q.stamina2 &&
        want.every(p => o.slice(24, 27).includes(P.indexOf(p)))) matches.push({state, seed, draws, o});
  };
  for (let s = now - 7200; s <= now + 600; s++) check(s, s, 0);
  console.log('direct clock-seed matches:', matches.length);
  if (!matches.length) {
    for (let s = now - 900; s <= now + 120; s++) {
      let st = s;
      for (let d = 0; d < 100000; d++) {
        const r = x.scanDraws(st, 100000 - d, q.cls, 1, N.indexOf(q.name), q.speed, q.stamina, -1, -1, -1) >>> 0;
        if (!r) break;
        d += r - 1; st = skip(st, r - 1); check(st, s, d); st = skip(st, 1);
      }
    }
    console.log('matches with extra draws:', matches.length);
  }
  for (const m of matches.slice(0, 10)) {
    const o = m.o;
    console.log(`\nlaunched ${new Date(m.seed * 1000).toLocaleTimeString()} (seed ${m.seed}), extra draws ${m.draws}`);
    console.log('field', [0,1,2,3,4,5].map(k => `${k+1}:${N[o[k*4]]} ${o[k*4+1]}/${o[k*4+2]} ${['Platinum','Gold','Bronze','Silver'][o[k*4+3]]}`).join(' | '));
    console.log('prizes', o.slice(24, 27).map(p => P[p]).join(', '));
    for (const single of [6, 7, 0]) for (const longc of [1, 0]) {
      x.race(m.state, q.cls, longc, 1, single); const places = out().slice(27);
      console.log(`${{6: 'mixed (page)', 7: 'single', 0: 'double'}[single]} ${longc ? 'long ' : 'short'} places ${places} -> top two ${[places.indexOf(1)+1, places.indexOf(2)+1]}`);
    }
  }
})();
