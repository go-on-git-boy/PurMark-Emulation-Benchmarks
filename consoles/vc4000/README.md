# Interton VC 4000 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Interton VC 4000 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/vc4000/Interton%20VC%204000%20Benchmark.bin)** (5.5 KB, a cartridge for the Interton VC 4000 and its relatives)

It plays by itself, needs no button, and stays on its result page. No system file is needed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| 42S=100% | 42 seconds are full speed. **Speed in per cent = 4200 / your measured seconds.** |
| The numbers behind FLIGHT, RACE, CROWD and BATTLE | The fewest pictures in one second, in the console's own time, **not the speed of the emulator**. They should be 10. |
| The number of eight signs | Made from the picture memory. **Version 2 has to show `FFB3310F`** and RIGHT. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The program, all pictures and the tune fit in the cartridge's 5.5 KB. So each scene is a short movement that plays forward and back, in 32 by 50 big squares. The console has no memory for a picture: the game sets the colors and squares of every row while the picture is being drawn. 10 times a second it loads what changes.

## Where it runs

- Full runs on a computer gave the right number at full speed in MAME 0.264 and in RetroArch's AmiArcadia 4.60. In AmiArcadia the colors of the ground are darker than those of the figures.
- Start it in MAME with `mame vc4000 -cart "Interton VC 4000 Benchmark.bin"`. AmiArcadia needs the core settings `amiarcadia_machine` = `Interton` and `amiarcadia_region` = `PAL`.
- On an Anbernic RG35XX SP (2026-12-29): right check number and full speed (50 pictures a second, none late) in MAME, busiest processor core 35 %, and in AmiArcadia with the two settings above, 32 %.
- Not run on a real console yet.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, letters, scenes, cats, band and pictures were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Interton.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
