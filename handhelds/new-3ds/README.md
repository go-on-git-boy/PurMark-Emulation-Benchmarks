# New 3DS Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download New 3DS Benchmark.3dsx](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/new-3ds/New%203DS%20Benchmark.3dsx)** (140 KB, for a New Nintendo 3DS)

No system file is needed. It is meant for the emulator Azahar.

**This console is too heavy for an Anbernic RG35XX SP.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4210 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. Citra shows 60, 44.2, 30 and 30, because it doesn't switch on the faster processor. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `6261F411`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of Azahar, with the option "New 3DS" on, as it is by default. **Use Azahar for this game.** Citra gives the same number, but fewer pictures.

It has not been run on a real console, where the sound may need the file `dspfirm.cdc` that home-made software usually asks for.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound, letters and shader were all made for this game. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- [libctru](https://github.com/devkitPro/libctru) and [citro3d](https://github.com/devkitPro/citro3d), both under the zlib license
- the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception
