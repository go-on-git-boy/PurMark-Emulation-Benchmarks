# Quake II Engine Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Quake II Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/quake2/Quake%20II%20Engine%20Benchmark.zip)** (2.0 MB, for engines that play Quake II)

Unpack it and open `pak0.pak` in the emulator. **The file has to keep its name and stay in its folder `baseq2`.** The folder above can have any name.

**It needs no file of Quake II, and nothing of Quake II is in it.**

**Choose the software renderer in the options of the emulator (`vitaquakeii_renderer` = `software`) and start the game again.** RetroArch may choose OpenGL by itself. In our test on a computer that gave wrong surfaces and unreadable text, and the run came to no end.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.8 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4280 / your measured seconds.**
- It shows no check number, because the steps are fixed in the file, and no pictures a second.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of vitaQuakeII (December 2026) on a computer, with the software renderer, went as it should.

On one handheld, an Anbernic RG35XX SP, it ran at about 97 % speed at 320 x 240 with our [faster vitaQuakeII core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/quake2-vitaquake2). It took 44.0 seconds instead of 42.8 with version 3 of the core. With version 2 it was 92 %, and FLIGHT was the heaviest scene with about 82 %. "Restart" does nothing in this core. The unchanged core hasn't been run there.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The levels, models, walls, sky, sounds, letters and recorded runs were all made for this game. File names such as `models/objects/r_explode` are the ones the engine asks for.
The game isn't made or approved by the owners of Quake II.

The tools (ericw-tools, GPL) only sort and light the levels. Nothing of them is in the file.
