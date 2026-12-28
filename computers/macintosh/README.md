# Macintosh Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Macintosh Benchmark.dsk](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/macintosh/Macintosh%20Benchmark.dsk)** (800 KB, for a Macintosh II, black and white)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Starting the computer comes before that.

**The emulator needs copyrighted system files that are not in this download: `MacII.ROM`, in the system folder.** We ran the game only with a small start file of our own (in `source/testrom`; it does nothing but start a disk). **It is untested with the real files.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 12, 15, 15, 12. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `DA3063FC`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Mini vMac (libretro, b36), with our own start file.

In RetroArch switch on **Settings > Video > Synchronization > Sync to Exact Content Framerate (G-Sync, FreeSync)**. This core passes on no steady sound, so without the setting the game can run faster than the real computer. In our run without it, and without screen synchronization (VSync), it did.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.8 seconds from the first scene to the result page, full speed is 42, with at most 33 % of one processor core, in the core Mini vMac, with our own start file.

It has not been run on a real computer yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by Apple.

No library is linked in.
