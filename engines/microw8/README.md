# MicroW8 Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download MicroW8 Engine Benchmark.uw8](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/microw8/MicroW8%20Engine%20Benchmark.uw8)** (167 KB, a cartridge for MicroW8)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as hard, and there are no levels to choose: twice the view distance in FLIGHT and RACE, textures of 64 x 64 points instead of 32 x 32 with a second
fine layer, all smoothed, clouds and their shadows, shots that light up floor and walls, and more ships, cars, trees, figures and robots. **Results of version 1 can't be compared.**

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land of smooth heights seen from above, 128 lines deep, with 44 ships and saucers, shots |
| RACE | a road with bends under a sky of clouds, 52 cars, trees and lamps |
| CROWD | 140 figures and beasts on a tiled square, shots that light it up, blasts |
| BATTLE | a maze with textured walls, floor and ceiling, 68 robots and figures, light from the shots, blasts |

The cartridge draws every point by itself, 320 by 240 of them in 256 colours. Each scene lasts 10.5 seconds at full speed.

**This one is very heavy.** By calculation our [faster MicroW8 core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/microw8-uw8) needs 43 to 74 % of one processor core of an Anbernic RG35XX SP,
and 94 % for the slowest picture. The unchanged emulator is too slow for it there: version 1 was already too heavy in part. These numbers are calculated. On the handheld our core took up to 74 %.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SAME RUN CHECK:** made from everything that moves. **Version 2 has to show `411AF5F0`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of MicroW8 0.2.2 and in our faster core for 64-bit ARM, in a simulated processor.

Version 1 ran on one handheld, an Anbernic RG35XX SP with our own system, in our [faster core](https://github.com/go-on-git-boy/h700-core-pack): 42.2 seconds instead of 42.0, with at most 33 % of one processor core, and the right check number. Version 2 took 42.2 seconds too, with at most 74 %, and showed the right check number. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh uw8 "MicroW8 Engine Benchmark.uw8"` on Ubuntu 24.04 with clang and lld (18.1), python3 and numpy (2.5.3). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the maker of MicroW8.

No library is linked in.
