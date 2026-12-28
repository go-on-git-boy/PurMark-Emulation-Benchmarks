# Game Gear Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game Gear Benchmark.gg](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gg/Game%20Gear%20Benchmark.gg)** (4 MB, for the Sega Game Gear)

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| Your speed | The small screen has no room for it. **Speed in per cent = 4200 / your measured seconds.** |
| FPS, LOW | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number that shows whether every run is the same. **Version 3 has to show `9FF224F3`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in PicoDrive (x86 and arm64), Genesis Plus GX, Gearsystem and SMS Plus GX.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second.
- Gearsystem plays it much louder than PicoDrive, so turn it down there.
- The file is larger than any cartridge of its time. An emulator with a limit of 1 MB can't start it.
- It is made for 60 pictures a second. At 50 (Europe) the seconds and the music are wrong.

<details>
<summary><b>Build</b></summary>

`sh ../../consoles/sms/source/build.sh gg "Game Gear Benchmark.gg"` on Ubuntu 24.04 with `sdcc` (4.2) and `python3`. This gives exactly the file above. The pictures and the music are finished files in the source. To make it harder, change only `source/load.h`.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

The cartridge contains the words "TMR SEGA", the mark that the console looks for. It is plain text.
One part by others is linked into it: helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
