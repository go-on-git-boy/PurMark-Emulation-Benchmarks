# WASM-4 Engine Benchmark, version 1

**[Download WASM-4 Engine Benchmark.wasm](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/engines/wasm4/WASM-4%20Engine%20Benchmark.wasm)** (48 KB, a cartridge for WASM-4)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land of heights seen from above with ships, saucers and shots |
| RACE | a road with bends and hills, cars, trees |
| CROWD | 72 figures and beasts on a square, shots, blasts |
| BATTLE | a maze with textured walls, floor and ceiling, robots, shots, blasts |

The cartridge draws every point by itself, 160 by 160 of them in 4 colours. Each scene lasts 10.5 seconds at full speed.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **CHECK:** made from everything that moves. **Version 1 has to show `F3F65EA4`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of WASM-4 on a computer gave the right number.

- **It can run much too fast.** This core passes on no steady sound, and the emulator then has only the screen to go by. In our run without screen synchronization it
  ran about 28 times too fast. In RetroArch switch on **Settings > Video > Synchronization > Sync to Exact Content Framerate (G-Sync, FreeSync)**. With it the run took 42 seconds.
- Players other than RetroArch may refuse to load the official core, because it doesn't name the mathematics library that it needs.

It has not been run on a handheld yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh w4 "WASM-4 Engine Benchmark.wasm"` on Ubuntu 24.04 with clang and lld (18.1), python3 and numpy (2.5.3). This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the makers of WASM-4.

No library is linked in.
