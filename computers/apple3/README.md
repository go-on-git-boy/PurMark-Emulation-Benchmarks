# Apple III Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Apple III Benchmark.po](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/apple3/Apple%20III%20Benchmark.po)** (140 KB, a disk of 140 KB for an Apple III or III Plus with 128 KB or more)

**MAME needs the system files of the computer and its drive (`apple3.rom` and `341-0028-a.rom`), which are copyrighted and not in this download.** We ran the game only with small start files of our own (`source/testrom/mkstart.py`), which read it from the disk. **It is untested with the real files.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.0, 2.6, 2.6 and 3.0. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `D14FD808`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. The disk starts by itself:

```sh
mame apple3 -flop1 "Apple III Benchmark.po"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 45.0 seconds from the first scene to the result page, full speed is 42. That is 93 % speed, with at most 99 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Apple.

Parts by others that are linked into it:

- helper routines of the [cc65](https://cc65.github.io/) compiler, under the [zlib license](cc65-LICENSE.txt)
