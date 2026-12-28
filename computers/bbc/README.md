# BBC Micro Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download BBC Micro Benchmark.ssd](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/bbc/BBC%20Micro%20Benchmark.ssd)** (a disc image of 200 KB)

For a BBC Micro Model B with 32 KB and a disc drive. SHIFT + BREAK starts it. Most emulators do that by themselves, otherwise type `*RUN GAME`. Some emulators write to the disc image, so keep a copy.

It needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Loading takes about 3 seconds before that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The BBC Micro has no clock that shows the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| BBC FPS, lowest | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Version 2 shows 4.1, 6.2, 12.5 and 5.0, as planned for each scene. |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `DC1A3D20`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on a computer, in RetroArch's official x86 core of b2 (December 2026) with its default settings. The full run gave the right SAME RUN CHECK. The other kinds of BBC Micro that the emulator offers were tried with version 1 only.
- On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 100 % speed, with at most 56 % of one processor core, in a sped-up build of the emulator from our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). It has not been run on a real BBC Micro.
- It is made for the 6502 of the Model B at 2 MHz and a 50 Hz television. A second processor is not used.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, maze, figures, tune, scene names and disc image were all made for this game. The text pages use the letters of the computer's own
teletext chip.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
