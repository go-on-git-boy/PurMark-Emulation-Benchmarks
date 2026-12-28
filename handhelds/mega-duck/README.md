# Mega Duck Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Mega Duck Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/mega-duck/Mega%20Duck%20Benchmark.bin)** (8 MB, for the Mega Duck / Cougar Boy)

It plays by itself, needs no button and no BIOS, and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 59.7 and 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN | A number that shows whether every run is the same. **Version 2 has to show `7BCBE930`**, the same as SHOULD BE below it. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** The four scenes are the same pictures as on the Game Boy, so the number is the same as there.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- A full run on a computer in SameDuck (x86, the version named in our core's page) gave the right number and 59.7 pictures a second. **No other emulator was tried.**
- **The file is 8 MB.** It chooses its pictures with both of the Mega Duck's cartridge registers (`0x0001` and `0xB000`), and SameDuck follows them. No cartridge that large is known to us, and an emulator without the second register shows wrong pictures from near the end of CROWD on.
- Version 2 has not been run on a handheld or on a real console yet.

[Version 1, the earlier game](version-1/) is still there.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by the makers of the Mega Duck.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
