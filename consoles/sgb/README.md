# Super Game Boy Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Super Game Boy Benchmark.gb](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/sgb/Super%20Game%20Boy%20Benchmark.gb)** (8 MB, for the Super Game Boy, in color with its own border)

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 59.7 and 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN | A number that shows whether every run is the same. **Version 2 has to show `7BDB324D`**, the same as SHOULD BE below it. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- **It runs only in emulators that start without the console's own start program (boot ROM).** That program looks for the maker's logo in the cartridge, and this file leaves the logo out on purpose, because it isn't ours. A real console refuses it for the same reason.
- Full runs on a computer gave the right number and full picture rate in mGBA 0.10.2 and in a newer mGBA (libretro, commit 0756cfb). The newer one runs a Super Game Boy at 61.2 pictures a second, so there a run at full speed takes about 41 seconds.
- The border and the colors show only in an emulator that knows the Super Game Boy, such as mGBA. Gambatte gave the right number too, but it plays the game as a plain Game Boy, without border and colors, and more quietly.
- On an Anbernic RG35XX SP (2026-12-29), the mGBA that comes with NextUI: right check number, full speed (59.5 pictures a second, none late).
- Not run on a real console yet.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, border, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
