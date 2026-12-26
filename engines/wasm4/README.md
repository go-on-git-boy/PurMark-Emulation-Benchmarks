# WASM-4 Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download WASM-4 Engine Benchmark.wasm](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/wasm4/WASM-4%20Engine%20Benchmark.wasm)** (51 KB, a cartridge for WASM-4)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

Land, road and halls worked out with more points and a longer view, clouds, two rows of hills, more ships, cars, trees, figures and robots.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land of heights seen from above with ships, saucers and shots |
| RACE | a road with bends and hills, cars, trees |
| CROWD | 112 figures and beasts on a square, shots, blasts |
| BATTLE | a maze with textured walls, floor and ceiling, robots, shots, blasts |

The cartridge draws every point by itself, 160 by 160 of them in 4 colours. Each scene lasts 10.5 seconds at full speed.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **CHECK:** made from everything that moves. **Version 2 has to show `1EAA5705`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of WASM-4 on a computer gave the right number.

- **It can run much too fast.** This core passes on no steady sound, and the emulator then has only the screen to go by. In our run without screen synchronization it
  ran about 28 times too fast. In RetroArch switch on **Settings > Video > Synchronization > Sync to Exact Content Framerate (G-Sync, FreeSync)**. With it the run took 42 seconds.
- Players other than RetroArch may refuse to load the official core, because it doesn't name the mathematics library that it needs.

We estimate the load on one core of an Anbernic RG35XX SP: FLIGHT 60 %, RACE 78 %, CROWD 65 %, BATTLE 90 %. That is a calculation, not a measurement. The measured run is below.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.3 seconds from the first scene to the result page, full speed is 42, in our WASM-4 core from the [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). Nobody has listened to it there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh w4 "WASM-4 Engine Benchmark.wasm"` on Ubuntu 24.04 with clang and lld (18.1), python3 and numpy (2.5.3). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the makers of WASM-4.

No library is linked in.
