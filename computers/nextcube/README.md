# NeXT Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NeXT Benchmark.img](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/nextcube/NeXT%20Benchmark.img)** (1.5 MB, a hard disk image for a NeXT Computer, NeXTcube or NeXTstation with 8 MB or more)

**An emulator needs the computer's own system file (in MAME `rev_2.5_v66.bin`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`). **It is untested with the real file.**

**No emulated disk has started it yet.** Our start file took the contents of the image from memory. The image is made to start by itself as the first SCSI hard disk.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.5, 4.0, 3.7 and 3.7 in MAME. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `3649058C`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what MAME's NeXTstation with 25 MHz can draw. They don't mean that the emulator is slow.**

## Where it runs

Full runs in MAME 0.289 on a computer, in the way described above, gave the right number as NeXTstation, NeXTstation Color, NeXT Computer and NeXTcube Turbo.

- MAME has no sound for these computers, so the runs were silent. The sound data was measured, but nobody has heard it.
- **NeXTstation Turbo and the Turbo colour computers are untested.** In MAME the first stays white, and the NeXTcube Turbo Color shows stripes.

It has not been run in another emulator, such as Previous, or on a real computer. We haven't tried it on a handheld yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by NeXT or Apple.

No library is linked in.
