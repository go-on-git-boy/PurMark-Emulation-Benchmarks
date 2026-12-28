# Neo Geo CD Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Neo Geo CD Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/neo-geo-cd/Neo%20Geo%20CD%20Benchmark.zip)** (2.6 MB, for the Neo Geo CD)

Unpack it, copy `Neo Geo CD Benchmark.cue` and `Neo Geo CD Benchmark.iso` to your Neo Geo CD games, and open the `.cue`. Don't rename them. NeoCD needs no BIOS file for it.

It plays by itself, needs no button and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| YOUR SPEED | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Steps of the game a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They are about 60 in every scene: at full speed RACE and BATTLE show a lowest of 59 and 58. |
| SAME RUN CHECK | **Version 3 has to show `6BFDC2A4`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- A full run on a computer gave the right number in NeoCD 2022 b1e04c7. No other emulator was tried. With the console's own BIOS files it is untested.
- **It has not been run on a handheld yet**, nor on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by the console's maker.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
