# Palm Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Palm Benchmark.prc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/palm/Palm%20Benchmark.prc)** (24 KB, for a Palm organizer with Palm OS 2 to 4 and 160 by 160 points, two shades)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Starting the organizer comes before that.

**The emulator needs a copyrighted system file that is not in this download: `palmos41-en-m515.rom`.** We ran the game only with a small start file of our own (in `source/testrom`; it is no Palm OS). **It is untested with the real file**, also whether the real system accepts the program.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated organizer's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the organizer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 14, 33, 25, 33. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `D893A3BE`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

**The few pictures a second are what the slow original organizer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Mu 1.3.3 (commit afaeb15), with our own start file.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.3 seconds from the first scene to the result page, full speed is 42, with at most 20 % of one processor core, in the core Mu, with our own start file.

It has not been run on a real organizer yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the organizer's maker is in it,
and the game isn't made or approved by Palm.

No library is linked in.
