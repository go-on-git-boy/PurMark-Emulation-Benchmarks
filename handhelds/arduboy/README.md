# Arduboy Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Arduboy Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/arduboy/Arduboy%20Benchmark.zip)** (the game is 26.7 KB and fits the 28 KB that an Arduboy leaves for games)

Unpack it and copy `Arduboy Benchmark.hex` to your Arduboy games. The text files are the licenses.

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The Arduboy has no clock that shows real time, so the game can't know how long a run really took. At full speed it takes 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| (your watch) | 42.0 seconds are 100 %. The result page doesn't show this. **Speed in per cent = 4200 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 30 in every scene. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from the pictures the game calculates. **Version 2 has to show `6F7792A5`** and RIGHT. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run on a computer gave the right CHECK in the Arduous libretro core for x86. No other emulator was tried.

**This version has not been run on a handheld yet**, nor on a real Arduboy.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, pictures, letters and sounds were made for this game. No logo or program of the console's maker was copied, no
bootloader is in the file, and the game isn't made or approved by Arduboy.

- **Music:** "RIFFAGE" by go-on-git-boy, played as two voices by the console's speaker, under the same license.

Two parts by others are linked into it: start code and small helpers of avr-libc ([modified BSD license](avr-libc-LICENSE.txt),
which has to come along with the game), and arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no
conditions for the result).

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).
