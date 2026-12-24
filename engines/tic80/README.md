# TIC-80 Engine Benchmark, version 1

**[Download TIC-80 Engine Benchmark.tic](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/engines/tic80/TIC-80%20Engine%20Benchmark.tic)** (64 KB, a cartridge for TIC-80)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land of 22 x 27 cells in perspective with sea, trees, 26 ships and saucers, shots |
| RACE | a road with bends and hills, 24 cars, trees and lamps on both sides |
| CROWD | 130 figures and beasts on a tiled square, shots that hit, blasts |
| BATTLE | a maze with textured walls, robots and figures, shots, blasts |

The game is written in Lua, so it mostly measures how fast the emulator runs that language. Each scene lasts 10.5 seconds at full speed.

The noise of shots and blasts differs a little from run to run. That comes from the emulator.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **CHECK:** made from everything that moves. **Version 1 has to show `85EEB1A6`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of TIC-80 on a computer gave the right number. The official arm64 core did so too, on a computer.

It has not been run on a handheld yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh "TIC-80 Engine Benchmark.tic"` on Ubuntu 24.04 with python3 and numpy (2.5.3). This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the makers of TIC-80.

No library is in the file.
