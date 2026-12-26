# CHIP-8 Engine Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download CHIP-8 Engine Benchmark.xo8](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/chip8/CHIP-8%20Engine%20Benchmark.xo8)** (63 KB, for emulators that know XO-CHIP, the largest kind of CHIP-8)

No other file is needed. An emulator for plain CHIP-8 can't run it.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land that scrolls sideways, with houses and trees, 8 ships and saucers |
| RACE | a road with bends, trees and 4 cars; the whole road changes at every step |
| CROWD | 20 marching figures on a tiled square |
| BATTLE | a walk through halls with textured walls, 2 robots, shots, blasts |

Each scene has 61 steps of 10 pictures. The game is made for 1,000 instructions a second, the default of JAXE. With more it looks and lasts the same, with fewer it
takes longer.

**This one is very light**, because the emulator simulates so little work. It shows that the emulator works, not how fast the handheld is.

White figures in front of grey ground turn darker there. That is how CHIP-8 mixes its two layers.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **CHECK:** made from everything that moves. **Version 1 has to show `7204`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of JAXE on a computer gave the right number. The official arm64 core did so too, on a computer.

**It is loud:** the emulator plays the beeper at full loudness, so turn the volume down first.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, in JAXE. Nobody has listened to it there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "CHIP-8 Engine Benchmark.xo8"` on Ubuntu 24.04 with python3 and numpy (2.5.3). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game.

No library is in the file.
