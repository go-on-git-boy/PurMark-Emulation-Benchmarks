# Quake II Engine Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Quake II Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/quake2/Quake%20II%20Engine%20Benchmark.zip)** (2.0 MB, for engines that play Quake II)

Unpack it and open `pak0.pak` in the emulator. **The file has to keep its name and stay in its folder `baseq2`.** The folder above can have any name.

**It needs no file of Quake II, and nothing of Quake II is in it.**

**Choose the software renderer in the options of the emulator (`vitaquakeii_renderer` = `software`) and start the game again.** RetroArch may choose OpenGL by itself. In our test on a computer that gave wrong surfaces and unreadable
text, and the run came to no end.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | wide land of 1,024 slopes with water, trees, crystals, houses, 44 ships and saucers that shoot rockets, up to 122 models at once |
| RACE | a road with bends and hills, 26 cars, trees, lamps, sparks, up to 113 models |
| CROWD | a square with columns and a stepped tower, 92 walking figures and beasts that fight, coloured light of shots and explosions |
| BATTLE | a maze with five kinds of walls, robots and figures, moving light, lava, shots, explosions |

The scenes are recorded runs in the file, always the same. The engine draws the levels, models, light, sparks and sky and mixes the sound, but doesn't
calculate the rules of a game.

The setting "Resolution" changes the load a lot (the default is 960 x 544). For a small handheld choose 320 x 240, and compare only with the same one.

Ships and shots pass very close to the camera at a few moments. That is not a fault of the emulator.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- It shows no check number, because the steps are fixed in the file, and no pictures a second.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of vitaQuakeII (December 2026) on a computer, with the software renderer, went as it should.

On one handheld, an Anbernic RG35XX SP, it ran at about 95 % speed at 320 x 240 with our [faster vitaQuakeII core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/quake2-vitaquake2). It took 44.0 seconds instead of 42 with version 3 of the core. With version 2 it was 92 %, and FLIGHT was the heaviest scene with about 82 %. "Restart" does nothing in this core. The unchanged core hasn't been run there.

Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`ERICW=/path/to/ericw-tools/bin bash source/build.sh OUT` on Ubuntu 24.04 with python3, numpy and ericw-tools 2.0.0-alpha9. It makes `OUT/baseq2/pak0.pak`.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The levels, models, walls, sky, sounds, letters and recorded runs were all made for this game. File names such as `models/objects/r_explode` are the ones the engine asks for.
The game isn't made or approved by the owners of Quake II.

The tools (ericw-tools, GPL) only sort and light the levels. Nothing of them is in the file.
