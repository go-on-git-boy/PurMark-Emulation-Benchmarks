# Amiga CDTV Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Amiga CDTV Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/amiga-cdtv/version-1/Amiga%20CDTV%20Benchmark.zip)** (22 KB, a disc with our own start file, for a Commodore CDTV)

Unpack it. In RetroArch with the core PUAE, use a system folder of its own and put `cdtv/kick34005.A500` into it. Set the core option for the model to CDTV and open the `.cue`.

**If you already have files with these names, keep them, and don't put ours in their place.** Ours are made by us, with nothing of Commodore's in them. Our file starts only discs of this simple kind, no ordinary games.

**A real CDTV won't start the disc,** because it looks for a trademark file of Commodore's, which we left out.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.9, 4.5, 4.1 and 5. |
| SAME RUN CHECK | A number made from everything that moves. It has to show **`18255209`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of PUAE (5.3.1), and in PUAE 2021. If a run there takes clearly less than 42 seconds, switch on VSync or "Sync to Exact Content Framerate".

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.5 seconds from the first scene to the result page, full speed is 42, with at most 44 % of one processor core, in the core PUAE 2021, with a free start program. It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. The start file was made for this game too. It isn't made or approved by Commodore or its successors.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
