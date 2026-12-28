# Game.com Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Game.com Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/game-com/version-2/Game.com%20Benchmark.zip)** (88 KB, for Tiger's Game.com)

1. Unpack it and copy `Game.com Benchmark.tgc` to your Game.com games.
2. The emulator asks for the console's own program under the name `gamecom.zip` in its system folder. **If you have no real one, put our `gamecom.zip` there**, without unpacking it. It is a small start program of our own, without any part of the maker's, and it starts only this game.

**If you already have a `gamecom.zip` there, keep it and don't replace it.** The game should then be found in the console's own menu, but that is untested.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SLOWEST SECOND:** the fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should be 30, 30, 30 and 21.
- **CHECK:** made from everything that moves and from every ray of the maze. **Version 2 has to show `A37D305C`**, and "as it should be". Another number means that the emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.8 seconds from the first scene to the result page, full speed is 42, with at most 59 % of one processor core, in the core Cub Spiele.Com, with our own start file.

A full run in RetroArch's official x86 core of Cub Spiele.Com 0.1.1 on a computer gave the right number, with our start program. It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for our games. The start of the cartridge file holds the nine letters by which the console
knows a cartridge. The game isn't made or approved by Tiger or Hasbro.

No library is linked in.
