# PDP-1 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PDP-1 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pdp1/PDP-1%20Benchmark.zip)** (7 KB, for the DEC PDP-1, a computer of 1959, with its round screen and a reader for paper tape)

Unpack the zip and start MAME 0.289 or newer in that folder:

```sh
mame pdp1 -ptap1 pdp1-benchmark.rim -autoboot_script "start in MAME.lua" -autoboot_delay 0
```

**The older MAME 0.264 crashes with every PDP-1.** No system file is needed. The script only presses the two switches that make the computer read the tape.

**The screen stays dark for about 20 seconds** while the computer reads the tape.

It plays by itself, needs no button, and stays on its result page. A run takes **about 66 seconds** at full speed, from the start to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS | **Fixed numbers, not measured in your run.** The computer has no clock, so we worked out each scene once: 8.0, 8.6, 6.9 and 5.9 pictures a second. Only your watch shows the speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `5ACFA391`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 on two computers gave the right number. SIMH calculates the same number, but it has no screen.

It runs in MAME. We haven't tried it on a handheld yet. It has not been run on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Digital Equipment.

No library is linked in.
