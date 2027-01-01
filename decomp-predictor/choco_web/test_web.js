// Checks race.wasm against every recorded race, and its prize draws against ff7man's frame finder.
const fs = require('fs');
const load = async p => (await WebAssembly.instantiate(fs.readFileSync(p))).instance.exports;
(async () => {
  const x = await load('choco_web/race.wasm'); x.init();
  const ref = await load('../psxcomputed/webapp/race-search.wasm');
  const html = fs.readFileSync('choco_web/chocobo.html', 'utf8');
  const NAMES = JSON.parse(html.match(/const NAMES = (\[.*?\]);/)[1].replace(/'/g, '"'));
  const out = () => Array.from(new Int32Array(x.memory.buffer, x.out(), 33));
  const jockeys = {};
  for (const [cls, letter] of [...'cbas'].entries()) {
    const lines = fs.readFileSync(`../ml/rank${letter}.csv`, 'utf8').split(/\r*\n/);
    const head = lines[0].trim().split(','), col = n => head.indexOf(n), races = new Map();
    for (const l of lines) {
      const r = l.trim().split(',');
      if (r.length < head.length || r[0] === 'raceid') continue;
      const k = [r[0], r[col('frame')], r[col('random')]].join();
      if (!races.has(k)) races.set(k, []);
      races.get(k).push(r);
    }
    const list = [...races.values()].filter(v => v.length === 6).slice(2);
    let order = 0, names = 0, finder = 0, scanned = 0, sampled = 0;
    const late = cls >= 2 ? 1 : 0;
    for (const [i, rows] of list.entries()) {
      const longc = cls && rows[0][col('random')] === '0' ? 1 : 0;
      let seed, o;
      for (const off of [70, 69, 68, 71, 72]) {
        seed = +rows[0][col('frame')] + off;
        x.card(seed, cls, late); o = out();
        if (rows.every((r, k) => o[k*4+1] === Math.floor(r[col('ts')] / 34))) {
          x.race(seed, cls, longc, late); o = out();
          if (rows.every((r, k) => o[27+k] === parseInt(r[col('winorder')], 16))) break;
        }
      }
      if (rows.every((r, k) => o[27+k] === parseInt(r[col('winorder')], 16))) order++;
      if (rows.every((r, k) => NAMES[o[k*4]] === r[col('name')])) names++;
      rows.forEach((r, k) => { const key = `ai${o[k*4+3]}=csv${r[col('jockey')]}`; jockeys[key] = (jockeys[key] || 0) + 1; });
      // ff7man's finder always draws prizes with the late-game flag on
      x.card(seed, cls, 1); const c = out();
      if (ref.scan(seed, 1, cls, c[1], c[2], c[0], c[24], c[25], c[26]) === 1) finder++;
      if (i % 500 === 0) {   // the search must find this card again
        sampled++; x.card(seed, cls, late); const d = out();
        const hit = x.scan(seed - 5000, 5001, cls, late, d[0], d[1], d[2], d[24], d[25], d[26]);
        if (hit > 0) scanned++;
      }
    }
    console.log(`class ${letter.toUpperCase()}: ${list.length} races | order ${order} | names ${names} | prizes agree with ff7man ${finder} | search ${scanned}/${sampled}`);
  }
  console.log(jockeys);
})();
