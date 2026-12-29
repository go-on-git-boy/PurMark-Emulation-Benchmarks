# Dingoo A320 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Dingoo A320 Benchmark.app](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/dingoo-a320/Dingoo%20A320%20Benchmark.app)** (3.5 MB, for the Dingoo A320 with its original system)

No system file is needed.

It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 30 everywhere. |
| SPEED, and the number of 1000 | How well the emulated console kept up in its own time. 100 and 1000 when it did. |
| SAME RUN CHECK | **Version 3 has to show `C276C2B1`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Speed in per cent = 4200 / your measured seconds.**

**Compare only results of the same version**, and with the same settings of the emulator. It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Full runs on a computer gave the right number at full speed in RetroArch's official x86 core of DingooEmu and in our [faster core](https://github.com/go-on-git-boy/h700-core-pack) for 64-bit ARM, in a simulated processor.
- **This version has not been run on a handheld yet**, nor on a real console. A real console may be slower.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by the console's maker. No library is linked in.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
