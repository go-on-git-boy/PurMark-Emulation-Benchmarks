# PSP Benchmark, version 4

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PSP Benchmark.iso](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/psp/PSP%20Benchmark.iso)** (7.8 MB)

The picture is wider, so a little more can be seen at the left and right.

It starts by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

![The title page, the four scenes and the result page](pictures.png)

*The speeds in this picture are from a slow computer without a graphics chip, not from a handheld.*

## The result page

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game writes a small file to the memory stick and reads its date, which emulators take from the device. So it stays right when the emulator is slow. |
| LOWEST | The fewest pictures a second in one step of that date (2 seconds). |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 60.0, unless the emulated console itself is too slow for the scene. |
| SCORE | 1000 x the geometric mean of REAL FPS / 60 over the four scenes. 1000 is full speed. |
| LAST TIME, BEST SCORE | Kept on the memory stick in `PSP/SAVEDATA/BNCH00001`. |
| SAME RUN CHECK | A number made from everything that moves by the game's rules. **Version 4 has to show `CE5F94FC`.** Another number means that the emulator calculated something differently. |
| NO CLOCK | The file dates don't move. Then only GAME FPS is known, so time the run with a watch. |

**The file date moves in steps of 2 seconds, so REAL FPS can be a few percent off in each scene.** To compare emulators that are close to each other, do several runs.

**Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or how much speed is to spare while the speed limit is on.

## Where it runs

- Three full runs on computers in PPSSPP (RetroArch's PSP core), two as an x86 and one as an arm64 program, gave the right number and 60.0 GAME FPS in every scene.
- **Version 4 ran on an Anbernic RG35XX SP** on 2026-12-28 with our faster core: score 978 of 1000 (mean of three runs), 56.5 to 60 pictures a second, with the right check number. The original core scored 880.
- The emulated console is busy for 13 to 16 of the 16.7 milliseconds of a picture. A real PSP may be slower than that.
- The program isn't signed, so a real PSP would only start it with custom firmware.
- Use the .iso. PPSSPP treats a bare .elf or .pbp as home-made software and then also imitates the console's second processor.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No libraries are used, and nothing from the PSP development kits. The game isn't made or approved by Sony.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
