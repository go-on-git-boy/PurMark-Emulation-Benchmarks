# Playdate Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download playdate-benchmark.pdx.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/playdate/playdate-benchmark.pdx.zip)** (28 KB, for the Playdate, in the emulator Cranked)

Open the zip in [Cranked](https://github.com/TheLogicMaster/Cranked) or its RetroArch core as it is. **Don't unpack it.** No system file is needed.

It has not been run on a real Playdate or in the maker's simulator, which can't run programs like this one.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. Cranked asks for at most 60. |
| THE RUN TOOK | The time of the four scenes. 42 seconds is right. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8BE01B17`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Three full runs on a computer gave the right number in the RetroArch core of Cranked, which we built from its source of December 2026. With three copies at once it reached 13 to 19 pictures a second.

- Cranked has no sound yet, so the game is silent there. Nobody has heard its sound.
- Cranked's core shows the picture with a blue tint. That isn't the game's fault.
- **If Cranked stops with "Unmapped memory access", start again.** Cranked can carry out some commands twice when a program works for long. The game works around that, but on a very slow device it may still happen.

It has not been run on a handheld.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Panic.

Parts by others that are linked into it:

- a few small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
