# Xbox Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Xbox Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/xbox/Xbox%20Benchmark.zip)** (122 KB, for the first Xbox (2001), a disc image with our own start files)

**This console is far too heavy for an Anbernic RG35XX SP.** The game is meant for stronger devices.

Unpack it. In RetroArch with the core xemu, copy the two files from `start-files` into the folder `xemu` of RetroArch's system folder. `mcpx_1.0.bin` keeps its name, and `flash.bin` has to be called `Complex_4627v1.03.bin` there, because the core looks for that name. Then open the disc image.

**If you already have files with these names, keep them, and don't put ours in their place.** Ours are a small start program made by us. It knows only what this game needs and starts no other game. With the real files our disc is untested.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** xemu gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second by the console's clock, and the fewest in one second. In xemu that clock runs in real time, so a slow emulator shows lower numbers. Full speed shows 60, 60, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `0BCAC358`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of xemu (0.8.136), with its option for OpenGL. That computer had no graphics chip and reached only 5 pictures a second, so **full speed hasn't been seen yet**.

It has not been run on a real console, with a real BIOS, in xemu as a program of its own, or with Vulkan. The game plays its music in two ways, because xemu lets only one of them be heard. If an emulator lets both be heard, it can sound like a short echo.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, shapes, sounds, letters and start files were all made for this game. No code, logo or BIOS part of the maker is in it, and it isn't made or approved by Microsoft.

Parts by others that are linked into it:

- the hardware library, pbkit and winapi of [nxdk](https://github.com/XboxDev/nxdk) ([MIT license](nxdk-LICENSE.txt))
- the C library pdclib, in the public domain (CC0)
