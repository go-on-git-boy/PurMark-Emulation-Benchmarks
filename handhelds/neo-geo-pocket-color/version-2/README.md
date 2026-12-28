# Neo Geo Pocket Color Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Neo Geo Pocket Color Benchmark.ngc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/neo-geo-pocket-color/version-2/Neo%20Geo%20Pocket%20Color%20Benchmark.ngc)** (512 KB, for the Neo Geo Pocket Color)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 60, 60 and 20. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `3281BACB`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right CHECK: Beetle NeoPop and RACE.

**The start of the file says "NOT MADE BY SNK CORPORATION".** RACE starts only games whose first words end in "BY SNK CORPORATION", so ours say how it is. A real console will most likely refuse the game.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.4 seconds from the first scene to the result page instead of 42.2, with at most 27 % of one processor core, in the core RACE. It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by SNK.

No library is linked in. The compiler SDCC is only a tool: it has no support for this console's processor, so our own program `tlcs.py` translates what it makes.
