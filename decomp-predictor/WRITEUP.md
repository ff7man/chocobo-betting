# Chocobo betting: what the game code actually does

**Try it:** [PC winner predictor](https://ff7man.github.io/decomp-predictor/pc.html) · [PlayStation winner predictor](https://ff7man.github.io/decomp-predictor/psx.html) · [Source](https://github.com/ff7man/chocobo-betting/tree/main/decomp-predictor)

The [Qhimm thread](https://forums.qhimm.com/index.php?topic=21011.0) and the tools in this repo were built by watching the game: memory dumps, byte edits, recorded races and machine learning. We now have decompiled source for both versions:

- **PC (1998):** [dudhasch/ff7-pc-decomp](https://github.com/dudhasch/ff7-pc-decomp), whose README says it rebuilds a byte-identical `ff7.exe`.
- **PlayStation:** [alan09086/ff7-decomp](https://github.com/alan09086/ff7-decomp), which includes the chocobo minigame.

Running that code turns prediction from a 60–76% guess into simulating the race.

## Assumptions that were wrong or incomplete

| What we thought | What the code shows |
|---|---|
| Winners might be decided in advance, or the game picks two favourites | Nothing is picked. The race is run step by step, and the random number generator decides it. There is catch-up logic (below). |
| Jockey colour has some effect on the result | It is how the game shows each racer's **pacing strategy**. |
| A "sprinting" chocobo sprints differently | For computer racers, the dash it should get when another racer is close is switched off in the released game. It still draws a random number there. |
| Intelligence does nothing | It picks the racing line and steering step **once, at setup**. Editing it afterwards changes nothing. |
| More stamina means longer dashes | Each dash step costs 1/300 of **maximum** stamina, so a full bar lasts about as many dash steps at any size. Stamina still matters for running above base speed. |
| PC seeds from the clock when the minigame loads | It does use `time()`, but at **game launch**. The generator then keeps running for the whole session. |
| PC and PlayStation behave alike | PlayStation reseeds from its frame counter **every time a race loads** (`srand(VSync(-1))`). PC does not. |
| The prize table only depends on class | A late-game flag (story progress 1000 or more) also changes the B, A and S draws. The older finders assume it is on. |
| The same six chocobos give the same race | Only if the generator is in the same state too. On PC, data left over from the previous race also matters. |

### Catch-up logic

- The chocobo in **last place** gets a 12.5% step boost, unless it is out of stamina.
- The **top three** are slowed before the dash point when they are not dashing, by 1/7, 1/8 and 1/9 (1/8, 1/9 and 1/10 for the early-sprint strategy).

### Jockey strategies

| Value | Colour | Behaviour |
|---|---|---|
| 0 | Platinum* | Holds a steady pace, dashes late |
| 1 | Gold | May dash at random while last, dashes late |
| 2 | Bronze | Pushes early while stamina is above a third, no late dash |
| 3 | Silver* | Like 0, and drifts back to its home lane late |

\* The older web tools in this repo call 0 "Silver" and 3 "Platinum". The forum memory dumps, `evalulator.py` and the in-game model tint (3 is tinted blue) point the other way, which is what this table and the new pages use. Nobody has checked it against the screen yet.

### Puzzles this explains

- **Freezing `rand()` hung the betting screen:** it keeps drawing until it has three different prizes.
- **Save states on the betting screen replay the same result:** the generator's state is saved with them.
- **Three different second races from one PC seed:** the count of random numbers used depends on when the first race was left.

## PlayStation: exact

The decompiled race code, compiled for the browser, reproduces the full finishing order of **all 124,837 recorded races** in [`ml/`](https://github.com/ff7man/chocobo-betting/tree/main/ml). The seed is the recorded frame plus a loading delay of 68–70 frames, picked by matching the starting speeds only.

The late-game flag matters here: with it off, only 34% of the A and 14% of the S recordings match. These are emulator recordings, not real hardware.

## PC: checked on a real game

The PC page simulates from your launch time. Two things were needed beyond reading the code, and both were found by testing real races:

1. **Rounding.** Neither all-single nor all-double floating point matched. Rounding the vector maths to single precision, but not the sine and cosine results, does. This was chosen to fit two races, and we have not proven why it is right.
2. **Leftover data.** The game never clears the racer array, so some values carry into the next race.

| Race | Class, course | Result | How it went |
|---|---|---|---|
| 1 | S, long | 1-3 | Used to choose the rounding |
| 2 | A, short | 6-1 | Used to choose the rounding |
| 3 | S, short | 6-2-3-4-5-1 | Predicted in advance, all six right |
| 4 | B, long | 5-3-2-1-6-4 | Predicted in advance, all six right |
| 5 | S, short | 3-1-5-6-4-2 | Predicted **wrong** (3-6), then matched after the leftover-data fix |
| 6 | A, long | 5-6-4-1-3-2 | Predicted in advance, all six right |
| 7 | B, short | 3-1 | Predicted in advance, winning bet right |

### Calling the next race

Because the PC generator keeps running, the next betting screen can be worked out from the last race. **Don't press Start during a race** if you want this. Start only works after the first two have finished, so your bet is safe, but skipping cuts off the other chocobos' run and changes what comes next.

## Still open

- C class and the Steam version have not been tested on a real game.
- Skipped races and battles between races: the page can search forward, but the leftover data there is untested.
- Two of the three second-race timings recorded earlier for the PC tool are off by one random number under the current rounding.
- Riding your own chocobo is not simulated.
