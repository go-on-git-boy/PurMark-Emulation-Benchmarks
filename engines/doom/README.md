# Doom Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Doom Engine Benchmark.wad](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/doom/Doom%20Engine%20Benchmark.wad)** (13.5 MB, for engines that play Doom)

It is a complete game file (IWAD). **It needs no file of Doom, and nothing of Doom is in it.**

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **50 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 45.3 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4530 / your measured seconds.**
- **HITS, CRYSTALS, PLACES, GAME TIME:** counted by the engine during the run. **Version 2 has to show 18 %, 38 %, 50 % and 45.** The number that each one has to be stands beside it. Others mean that the engine calculated something differently. The numbers appear one after the other within a few seconds.
- It shows no pictures a second, because a game file for Doom can't count them.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of PrBoom (commit 7a34800) on a computer gave the right numbers. The official arm64 core did so too, on a computer.

It ran on one handheld, an Anbernic RG35XX SP with our own system. The usual PrBoom core needed 70.2 seconds instead of 45.3, which is 65 % speed. Our [faster PrBoom core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/doom-prboom) needed 48.1 seconds in its versions 1 and 2, 94 % speed. The numbers on the result page were right with the test build. FLIGHT is the heaviest scene.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The level, figures, walls, sky, sounds, instruments, letters and the recorded run were all made for this game. The names of the parts in the file, such as
`POSSA1`, are the ones the engine asks for. The game isn't made or approved by the owners of Doom.

zdbsp (GPL) is only a tool that sorts the level for drawing. Nothing of it is in the file.
