# MicroW8 Engine Benchmark, version 1

**[Download MicroW8 Engine Benchmark.uw8](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/engines/microw8/MicroW8%20Engine%20Benchmark.uw8)** (127 KB, a cartridge for MicroW8)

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
| CROWD | 128 figures and beasts on a square, shots, blasts |
| BATTLE | a maze with textured walls, floor and ceiling, robots, shots, blasts |

The cartridge draws every point by itself, 320 by 240 of them in 256 colours. Each scene lasts 10.5 seconds at full speed.

**This one is heavy.** We estimate that RACE and BATTLE need about a quarter more than one processor core of an Anbernic RG35XX SP can do. That is not a measurement.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SAME RUN CHECK:** made from everything that moves. **Version 1 has to show `4C48F2C6`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of MicroW8 0.2.2 on a computer gave the right number.

It has not been run on a handheld yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh uw8 "MicroW8 Engine Benchmark.uw8"` on Ubuntu 24.04 with clang and lld (18.1), python3 and numpy (2.5.3). This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the maker of MicroW8.

No library is linked in.
