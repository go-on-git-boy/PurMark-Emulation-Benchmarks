# PC-88 VA Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PC-88 VA Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pc88va/PC-88%20VA%20Benchmark.zip)** (124 KB, a start disk for a NEC PC-88 VA (1987) with 512 KB, with our own start files)

Unpack it and start MAME in that folder:

```sh
mame pc88va -rompath mame -flop1 "PC-88 VA Benchmark.hdm"
```

**It needs a new MAME:** 0.289 works. In 0.264 the ships and cars are missing and the picture is wrong.

The folder `mame/pc88va` holds start files of our own: a small program that reads this disk, and files full of zeros. MAME warns that they aren't the real ones and starts all the same. **If you have the real files, keep them, and never copy ours over them.** With the real files the disk is untested.

For the older PC-8801 there is the [PC-88 Benchmark](../pc88/).

It plays by itself, needs no button, and stays on its result page. A run takes **about 50 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 44 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 44000 / seconds | Divide 44000 by your measured seconds. 44 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.5, 5, 15 and 3. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `0C367E10`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 on a computer gave the right number.

It has not been run in another emulator, or on a real computer. MAME is too heavy for most handhelds, and an Anbernic RG35XX SP has no other emulator for this computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. The start files were made for this game too. It isn't made or approved by NEC.

No library is linked in.
