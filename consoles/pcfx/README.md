# PC-FX Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PC-FX Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/pcfx/PC-FX%20Benchmark.zip)** (8.5 MB, for the PC-FX)

Unpack it, copy `PC-FX Benchmark.cue` and `PC-FX Benchmark.bin` to your PC-FX games, and open the `.cue`. Don't rename them.

**It needs our own start ROM:** copy `pcfx.rom`, in the folder `start-rom` of the download, to the place where your emulator looks for the system ROM (RetroArch: the system folder). It has nothing of the console's makers in it and works only for this game. **If you already have a `pcfx.rom` there, keep a copy and put it back afterwards.**

This version plays prepared pictures from the disc, so it mostly tests disc and picture output.

It plays by itself, needs no button and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | **Speed in per cent = 4193 / your measured seconds.** |
| PICTURES, LOWEST | New pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. 30 is full speed. |
| SAME RUN CHECK | **Version 3 has to show `22DCF01F`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- A full run on a computer gave the right number in Beetle PC-FX v0.9.36.5 c1650ba. No other emulator was tried.
- **It has not been run on a handheld yet**, nor on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by the console's maker.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into it: helpers of libgcc, under the GPL with the GCC Runtime Library Exception, which frees programs from it. The steps for the disc drive follow liberis by Alex Marshall, MIT license.

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
