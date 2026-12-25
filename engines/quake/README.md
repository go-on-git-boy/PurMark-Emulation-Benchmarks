# Quake Engine Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Quake Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/quake/Quake%20Engine%20Benchmark.zip)** (1.5 MB, for engines that play Quake)

Unpack it and open `pak0.pak` in the emulator. **The file has to keep its name and stay in its folder `id1`.** The folder above can have any name.

**It needs no file of Quake, and nothing of Quake is in it.**

**Choose the software renderer in the options of the emulator (`tyrquake_renderer` = `software`) and start the game again.** RetroArch may choose OpenGL by itself. In our test on a computer the picture then stayed black.

**If you downloaded it before December 24, 2026, 6 PM (Pacific time), get the new file.** With the old one, "Restart" in the pause menu ended in the engine's text console. Now it starts the run again. The run itself is the same, so results of both files can be compared.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | wide land of 1,024 slopes with water, 150 trees and crystals, houses, 38 ships and saucers that shoot at each other |
| RACE | a road with bends and hills of 1,160 pieces, cars, trees, lamps, sparks |
| CROWD | a square with columns and a stepped tower, about 90 walking figures and beasts that fight, water |
| BATTLE | a maze with five kinds of walls, 66 robots and figures, moving light, lava, shots, explosions |

Each scene has 630 steps, 60 a second. The setting "Resolution" changes the load a lot: compare only with the same one (the default is 320 x 200).

Ships fly through the camera at a few moments. That is not a fault of the emulator.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SAME RUN CHECK:** made from the places of all moving things in every step. **Version 1 has to show `40E6B0A5`**, and "as it should be". Another number means that
  the engine calculated something differently, that a step took longer than 4 pictures, or that it doesn't run at 60 pictures a second.
- It shows no pictures a second.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of TyrQuake 0.62 (commit cb8e54f) on a computer, with the software renderer, gave the right number.

On one handheld, an Anbernic RG35XX SP, it ran at about 98 % speed with our [faster TyrQuake core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/quake-tyrquake), and the check number was right. It took 42.6 and 42.8 seconds instead of 42 with version 2 of the core, and 43.0 with version 1. The unchanged core hasn't been run there. We estimate that it is a little too slow in FLIGHT and CROWD.

Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`GMQCC=/path/to/gmqcc ERICW=/path/to/ericw-tools/bin bash source/build.sh OUT` on Ubuntu 24.04 with python3, numpy, gmqcc 0.3.6 and ericw-tools 0.18.1.
It makes `OUT/id1/pak0.pak`. The level for "Restart" is a copy of the title level that we put into the finished file. We haven't built that file again from the start.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The levels, models, walls, sky, sounds, letters and the game program were all made for this game. File names such as `progs/player.mdl` are the ones the engine asks for.
The game isn't made or approved by the owners of Quake.

The tools (gmqcc, MIT, and ericw-tools, GPL) only translate the game program or sort and light the levels. Nothing of them is in the file.
