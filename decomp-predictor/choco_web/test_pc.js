// Checks pc.wasm against ff7man's recorded PC runs (chocobo-betting/pc/data).
const fs = require('fs');
(async () => {
  const x = (await WebAssembly.instantiate(fs.readFileSync('choco_web/pc.wasm'), {env: {sin: Math.sin, cos: Math.cos}})).instance.exports;
  x.init();
  const {names, prizes} = JSON.parse(fs.readFileSync('choco_web/pc_text.json'));
  const out = () => Array.from(new Int32Array(x.memory.buffer, x.out(), 33));
  const seed = 1672597506;
  x.card(seed, 0, 0); let o = out();
  const show = o => [0,1,2,3,4,5].map(k => `${o[k*4+1]}/${o[k*4+2]} ${names[o[k*4]]}`).join(', ');
  console.log('race 1 field :', show(o), '| prizes', o.slice(24, 27).map(p => prizes[p]).join(', '));
  console.log('recorded     : 85/273 TERRY, 78/263 T, 76/264 TIM, 74/276 JOHN, 84/272 JU, 82/256 GEORGE | Hi-Potion, Turbo Ether, Megalixir');
  for (const single of [0, 7, 6]) {
    x.race(seed, 0, 0, 0, single); o = out();
    const frames = x.frames(), trace = Array.from(new Uint32Array(x.memory.buffer, x.trace(), frames));
    console.log(`\nfp ${{6: 'mixed (page)', 7: 'single', 0: 'double'}[single]}: ${frames} frames, 2nd place at frame ${x.second()}, calls ${trace[x.second()]}..${trace[frames-1]}, places ${o.slice(27)}`);
    // Race 2 fields ff7man saw began this many calls after race 1's 516 setup calls.
    for (const gap of [17908, 17964, 18017]) {
      const target = 516 + gap, at = trace.indexOf(target);
      let near = trace.reduce((a, b) => Math.abs(b - target) < Math.abs(a - target) ? b : a);
      console.log(`  gap ${gap}: ${at >= 0 ? 'EXACT, end of frame ' + at : 'no frame ends there; nearest differs by ' + (near - target)}`);
    }
  }
})();
