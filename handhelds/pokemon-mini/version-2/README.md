# Pokemon mini Benchmark, version 2

The earlier game. [The current version is here](../).

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Pokemon mini Benchmark.min](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/pokemon-mini/version-2/Pokemon%20mini%20Benchmark.min)** (64 KB, for the Pokémon mini)

It plays by itself, needs no button and no BIOS file, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| (your watch) | 42.2 seconds are 100 %. The result page doesn't show this. **Speed in per cent = 4220 / your measured seconds.** |
| FPS | The fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should be 12, 09, 12 and 06. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `0ADBA254`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: PokeMini, with the free BIOS built into the emulator. **With the console's own BIOS file it is untested**, and that may refuse the game, because the word it looks for in a cartridge is left out.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.3 seconds from the first scene to the result page instead of 42, with at most 22 % of one processor core, in the core PokeMini. It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Nintendo or The Pokémon Company.

No library and nobody else's code is in the game.
