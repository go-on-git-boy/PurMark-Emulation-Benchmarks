# ZX80 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ZX80 Benchmark.o](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/zx80/ZX80%20Benchmark.o)** (15 KB, a program file for a Sinclair ZX80 with its own 4 KB system file and the 16 KB memory pack)

**The emulator needs the computer's own system file (zx80.rom), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

**Warning: on a real ZX80 the picture flashes about twice a second.** The computer can't calculate and show a picture at the same time. If you are sensitive to flashing light, don't watch it there. MAME keeps the last picture, so nothing flashes.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | **Fixed numbers, not measured in your run.** The computer has no clock, so we measured each scene once in MAME: 2.1, 2.5, 2.0 and 2.2 pictures a second. Only your watch shows the speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `7E9291E3`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame zx80 -ramsize 16K -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.6 seconds from the first scene to the result page, full speed is 42, with at most 74 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Sinclair.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
