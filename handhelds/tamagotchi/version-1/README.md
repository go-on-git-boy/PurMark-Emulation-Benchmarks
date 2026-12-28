# Tamagotchi Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Tamagotchi Benchmark.b](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/tamagotchi/version-1/Tamagotchi%20Benchmark.b)** (12 KB, a program for the first Tamagotchi (P1, 1996))

In RetroArch with the core TamaLIBretro, open `Tamagotchi Benchmark.b`. No other file is needed. It takes the place of the toy's own program, which isn't in this download.

It plays by itself, needs no button, and stays on its result page. A run takes **about 48 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 43.3 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | Divide 4330 by your measured seconds. 43.3 seconds are full speed. |
| FPS | Pictures a second in the toy's own time, **not the speed of the emulator**. Full speed shows 3.4, 2.4, 3 and 3.5. |
| RIGHT and a number | A number made from everything that moves. **Version 1 has to show `5ACDF68C`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

The display is small, so five result pages take turns.

Full runs on a computer gave the right number in TamaLIBretro (official x86 version) and in MAME 0.264, where the file has to be `tama.bin` in a `tama.zip`.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, with at most 4 % of one processor core, in the core TamaLIBretro. The time wasn't clear.

It has not been run on a real Tamagotchi.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Bandai.

No library is linked in.
