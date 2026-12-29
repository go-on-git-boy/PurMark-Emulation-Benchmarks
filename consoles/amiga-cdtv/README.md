# Amiga CDTV Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Amiga CDTV Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/amiga-cdtv/Amiga%20CDTV%20Benchmark.zip)** (4.9 MB, a disc with our own start file, for the Commodore CDTV)

Unpack it, copy `Amiga CDTV Benchmark.cue` and `Amiga CDTV Benchmark.iso` to your CDTV games, and open the `.cue`. Don't rename them. In RetroArch use the core PUAE or PUAE 2021 and set its model option to CDTV.

**It needs our own start file:** copy `kick34005.A500`, in the folder `start-rom` of the download, to RetroArch's system folder. It has nothing of Commodore's in it and starts only discs of this simple kind, no ordinary games. **If you already have a `kick34005.A500` there, keep a copy and put it back afterwards.** Amiga games need yours.

This version plays prepared pictures from the disc, so it mostly tests disc and picture output.

It plays by itself, needs no button and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| PICTURES, LOWEST | New pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. 12, 20, 12 and 10 are right for FLIGHT, RACE, CROWD and BATTLE, with 11, 19, 12 and 10 as the lowest. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | **Version 2 has to show `22DCF01F`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on a computer gave the right number and all pictures in PUAE 2021 (2.6.1, commit 7a985e9) and in PUAE 5.3.1 (commit 5f08f5b).
- **A real CDTV won't start the disc,** because it looks for a trademark file of Commodore's, which we left out.
- Version 2 has not been run on a handheld yet.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start file, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Commodore or its successors.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
