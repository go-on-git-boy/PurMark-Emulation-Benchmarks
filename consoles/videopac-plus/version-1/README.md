# Videopac+ G7400 Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Videopac+ G7400 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/videopac-plus/version-1/Videopac%2B%20G7400%20Benchmark.zip)** (9 KB, a cartridge for the Philips Videopac+ G7400, with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `own-g7400.bin`.

- **You have no `g7400.bin`:** put ours into the emulator's system folder and name it `g7400.bin`.
- **You have a real `g7400.bin`: don't replace it.** The game asks it only for the start and the interrupt, but it is untested with the real file.

In RetroArch use the core O2EM and set its option "Console Hardware" to "Videopac+ G7400 (European)". In MAME the cartridge needs the type `o2_ktaa`, which only a list of software can tell it.

For the older console there is the [Odyssey 2 Benchmark](../../odyssey2/).

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | Divide 4200 by your measured seconds. 42 seconds are full speed. |
| LOWEST FPS | The slowest second of each scene in the console's own time, **not the speed of the emulator**. Full speed shows 25, 16, 25 and 25. |
| CHECK | A number made from everything that moves. **Version 1 has to show `030AB6E3`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in the core O2EM 1.18 (official x86 version) and in MAME 0.264, both with our own start file.

Version 1 ran on an Anbernic RG35XX SP with our own system: 42.3 seconds from the first scene to the result page, full speed is 42, with at most 19 % of one processor core, in the core O2EM, with our own start program. It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Philips.

No library is linked in.
