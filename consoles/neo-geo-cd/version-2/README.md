# Neo Geo CD Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Neo Geo CD Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/neo-geo-cd/version-2/Neo%20Geo%20CD%20Benchmark.zip)** (67 KB, for the Neo Geo CD)

Unpack it, copy `Neo Geo CD Benchmark.cue` and `Neo Geo CD Benchmark.iso` to your Neo Geo CD games, and open the `.cue`. Don't rename them.

It plays by itself, needs no button and in NeoCD no BIOS file, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it takes 42.3 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| 42.3 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4230 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 30 everywhere. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `1E1F7785`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: NeoCD. That was with the simple BIOS built into the emulator. **With the console's own BIOS files it is untested**, and they may refuse the disc, because it holds none of the maker's files or logos. FBNeo wants those BIOS files, so the game is untested there too.

Our [NeoCD core with faster sprites](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/neo-geo-cd-neocd) gave the right CHECK too, on a computer.

On one handheld, an Anbernic RG35XX SP with our own system, that core ran it at full speed with the right CHECK: 42.4 seconds instead of 42.3, 30 pictures a second in every scene, and at most 27 % of one processor core. The usual core hasn't been run there.

It has not been run on a real console yet.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by SNK.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
