# Decomp-based chocobo winner predictors

Thanks to the decomp projects for psx and pc we can now run the races in browser at compute speeds and instantly determine the winners 100% of the time. 

Read [WRITEUP.md](WRITEUP.md) to learn more about what the decomps taught us.

- [pc.html](pc.html): PC 1998/2013/2026 ([live](https://ff7man.github.io/decomp-predictor/pc.html))
- [psx.html](psx.html): PlayStation ([live](https://ff7man.github.io/decomp-predictor/psx.html))

Each page is a single self-contained file.

## Rebuilding

Needs Python 3, Node, LLVM clang with the wasm target, and `rust-lld`. The clang path in the build scripts is the Homebrew one.

Put these in this folder (they are git-ignored):

| Path | What |
|---|---|
| `ff7-pc-decomp/` | https://github.com/dudhasch/ff7-pc-decomp (built with commit `927dc44`) |
| `ff7-decomp-psx/` | https://github.com/alan09086/ff7-decomp (built with commit `3866c41`) |
| `chocobo.lgp` | From your PC copy of the game |
| `disc/SCUS_941.63`, `disc/MINI/CHOCOBO.DAT` | From your PlayStation disc |

```sh
# PC -> choco_web/chocobo_pc.html (published as pc.html)
python3 choco_web/make_template_pc.py && python3 choco_web/build_pc.py

# PlayStation -> choco_web/chocobo.html (published as psx.html)
python3 choco_sim/build.py && python3 choco_web/build_web.py
```

## Checking

```sh
node choco_web/test_web.js          # all recorded PSX races
node choco_web/test_pc_ff7man.js    # PC field and prizes against ../pc/pc-race-model.js
TZ=America/Chicago node choco_web/find_race.js choco_web/races/race1.json
```

`find_race.js` finds first races after launch. The files in `choco_web/races/` for later races are a record of results.

## Licence

The PlayStation decompilation is AGPL-3.0, so this folder is released under AGPL-3.0 ([LICENSE](LICENSE)). The PC decompilation is CC0.
