# Neo Geo Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Neo Geo Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/neo-geo/Neo%20Geo%20Benchmark.zip)** (3.4 MB, a cartridge for the Neo Geo AES, with our own start files)

Unpack it. The console starts through programs of its own, which are copyrighted and not in this download. In their place we made `aes.zip`, which starts this cartridge.

- **You have no `aes.zip`:** put ours into the emulator's system folder. In RetroArch use the core Geolith, set its system type to AES, and open `Neo Geo Benchmark.neo`.
- **You have a real `aes.zip`: don't replace it.** Keep a second system folder for this game. It is untested with the real files.

FBNeo only takes games from its own list, so it can't start this one.

It plays by itself, needs no button and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| YOUR SPEED | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Steps of the game a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. |
| SAME RUN CHECK | **Version 2 has to show `6BFDC2A4`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- A full run on a computer gave the right number in Geolith 0.5.1. No other emulator was tried.
- **It has not been run on a handheld yet**, nor on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by the console's maker.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).
