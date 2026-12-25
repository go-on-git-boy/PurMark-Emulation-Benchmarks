# Odyssey 2 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Odyssey 2 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/odyssey2/Odyssey%202%20Benchmark.bin)** (12 KB, for the Magnavox Odyssey 2 / Philips Videopac)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**The emulator needs `o2rom.bin`, a copyrighted start program of the console, in the system folder. It is not in this download.** We ran the game only with a small
start program of our own (`source/mkstart.py`). **It is untested with the original.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is much heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The number after "at" is how many new pictures the game makes a second.

| Scene | Version 1 | Version 2 |
|---|---|---|
| FLIGHT | 4 saucers, 3 ships and 3 clouds at 20 | 16 more ships and clouds that fly in rows, at 30 |
| RACE | 4 cars and 8 trees at 20 | 16 more trees that move with the bends, at 20 |
| CROWD | 8 figures and 16 that stand still at 20 | 24 figures, all of them walk, at 30 |
| BATTLE | 4 figures and 6 looks ahead at 20 | the same and up to 16 marks on the floor at 30 |

Now every figure and every sign that the picture chip has is in use (4 + 12 + 16). BATTLE's looks ahead are marked in white.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 30 | ships and saucers over moving lines |
| RACE | 20 | cars that come towards you |
| CROWD | 30 | figures that run and jump on floors |
| BATTLE | 30 | a maze from above with robots; the white marks are the looks ahead |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

Letters and some figures are the ones built into the picture chip.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS:** the slowest second of each scene in the console's own time, **not the speed of the emulator**. They should be 30, 20, 30 and 30.
- **Check number:** made from everything that moves. **Version 2 has to show `31336CB1`**, and "right". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs on a computer gave the right check number in the core O2EM 1.18 (official x86 version) and in MAME 0.264, both with our own start program.

**The file was repaired on 24 December 2026.** The first file of version 2 showed a wrong check number and doubled letters in MAME, because it wrote four values into the wrong memory. O2EM
hides that fault. The scenes and the right number are the same, so results stay comparable. If your file shows another number, get the new one.

On one handheld, an Anbernic RG35XX SP with our own system, it ran at full speed with the right check number: 42.1 seconds instead of 42 in O2EM, with at most 14 % of one processor core. That was with our own start program too.

It has not been run on a real console yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Odyssey 2 Benchmark.bin"` on Ubuntu 24.04 with python3 and Python's own library. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The other pictures, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the makers of the Odyssey 2.

No library is linked in. The compiler and assembler in `source` were made for these games too.
