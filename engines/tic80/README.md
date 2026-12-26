# TIC-80 Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TIC-80 Engine Benchmark.tic](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/tic80/TIC-80%20Engine%20Benchmark.tic)** (65 KB, a cartridge for TIC-80)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

Finer and wider land, longer view on the road, more cars, ships, figures and robots, pictures on floor and ceiling in BATTLE.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land of 33 x 41 cells in perspective with sea, trees, 56 ships and saucers, shots |
| RACE | a road of 150 pieces with bends, two rows of hills, 48 cars, trees and lamps on both sides, two textured triangles for each near piece of road |
| CROWD | 400 figures and beasts on a tiled square, shots that hit, blasts |
| BATTLE | a maze with textured walls, floor and ceiling, up to 64 robots and figures, shots, blasts |

The game is written in Lua, so it mostly measures how fast the emulator runs that language. Each scene lasts 10.5 seconds at full speed.

The noise of shots and blasts differs a little from run to run. That comes from the emulator.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **CHECK:** made from everything that moves. **Version 2 has to show `C37E5E47`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of TIC-80 on a computer gave the right number. The official arm64 core did so too, on a computer.

We estimate the load on one core of an Anbernic RG35XX SP: FLIGHT 116 %, RACE 113 %, CROWD 85 %, BATTLE 73 %. So FLIGHT and RACE may run a little below full speed there. That is a calculation, not a measurement. The measured run is below.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.5 seconds from the first scene to the result page, full speed is 42, in our TIC-80 core from the [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). Nobody has listened to it there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "TIC-80 Engine Benchmark.tic"` on Ubuntu 24.04 with python3 and numpy (2.5.3). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the makers of TIC-80.

No library is in the file.
