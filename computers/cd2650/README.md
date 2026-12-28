# Signetics 2650 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Signetics 2650 Benchmark.pgm](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/cd2650/Signetics%202650%20Benchmark.pgm)** (24 KB, a program for the Central Data 2650, a computer around the processor Signetics 2650, with 32 KB)

**The emulator needs the computer's own system file (cd2650.rom and char.rom), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | **Fixed numbers, not measured in your run.** The computer has no clock, so we measured each scene once in MAME: 0.7, 0.9, 1.0 and 0.8 pictures a second. Only your watch shows the speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `276D31D2`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

Full runs in MAME 0.264 on two computers gave the right number. It has not been run in newer versions. Start it with:

```sh
mame cd2650 -quik "Signetics 2650 Benchmark.pgm"
```

It ran on one handheld, an Anbernic RG35XX SP with our own system, and reached its result page with the right check number, in MAME. The time couldn't be measured.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Signetics or Central Data.

No library is linked in.
