// Compares pc.wasm's field and prize draws with ff7man's PC predictor model.
const fs = require('fs');
const M = require('../../pc/pc-race-model.js');
(async () => {
  const x = (await WebAssembly.instantiate(fs.readFileSync('choco_web/pc.wasm'), {env: {sin: Math.sin, cos: Math.cos}})).instance.exports;
  x.init();
  const {names, prizes} = JSON.parse(fs.readFileSync('choco_web/pc_text.json'));
  const norm = s => s.replace(/ (Materia)$/, '').replace('Counter Attack', 'Counter');
  const N = 100000;
  for (const [cls, rank] of [...'CBAS'].entries()) {
    let field = 0, prize = 0, prizeOff = 0, example;
    for (let i = 0; i < N; i++) {
      // half consecutive clock seconds, half arbitrary generator states (later races)
      const seed = i < N / 2 ? 1672597506 + i : Math.imul(i, 2654435761) >>> 0;
      const rng = new M.WindowsCRand(seed);
      const f = M.generatePcFieldWithRandom(rng, rank), p = M.generatePcPrizesWithRandom(rng, rank);
      x.card(seed, cls, 1);
      let o = new Int32Array(x.memory.buffer, x.out(), 33);
      const same = f.entrants.every((e, k) => e.name === names[o[k*4]] && e.topSpeed === o[k*4+1] && e.stamina === o[k*4+2] && e.aiType === o[k*4+3]);
      if (same) field++; else example ??= {seed, theirs: f.entrants[0], ours: Array.from(o.slice(0, 4))};
      const theirs = p.prizes.map(norm).join();
      if (theirs === [24,25,26].map(j => norm(prizes[o[j]])).join()) prize++; else example ??= {seed, theirs, ours: [24,25,26].map(j => prizes[o[j]])};
      x.card(seed, cls, 0); o = new Int32Array(x.memory.buffer, x.out(), 33);
      if (theirs !== [24,25,26].map(j => norm(prizes[o[j]])).join()) prizeOff++;
    }
    console.log(`class ${rank}: ${N} seeds | field match ${field} | prizes match (late on) ${prize} | prizes differ with late off ${prizeOff}`);
    if (example) console.log(example);
  }
})();
