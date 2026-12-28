# PlayStation 2 Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download PlayStation 2 Benchmark.elf](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps2/version-1/PlayStation%202%20Benchmark.elf)** (312 KB, for emulators and loaders that open a program directly)

No disc and no memory card are needed. In the emulator Play! no BIOS is needed either.

**This console is far too heavy for an Anbernic RG35XX SP.** The game is meant for stronger devices.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 60, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `F1A33506`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of Play!, with the OpenGL driver "glcore".

- In RetroArch, Play! needs the OpenGL driver ("gl" or "glcore").
- It has not been run in PCSX2, which needs the console's own BIOS, or on a real console. There the scenes can look or run differently.
- Far ground can flicker. Play! has no smaller copies of textures, so the game uses none.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, shapes, sounds and letters were all made for this game. No code, logo or BIOS part of the maker is in it, and it isn't made or approved by Sony.

Parts by others that are linked into it:

- parts of [ps2sdk](https://github.com/ps2dev/ps2sdk), Copyright ps2dev, licensed under the [Academic Free License version 2.0](ps2sdk-LICENSE.txt)
- the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
