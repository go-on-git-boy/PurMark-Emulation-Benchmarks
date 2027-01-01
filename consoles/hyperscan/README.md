# HyperScan Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download HyperScan Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/hyperscan/HyperScan%20Benchmark.bin)** (18 MB, a disc image for the Mattel HyperScan)

Open it in RetroArch with the core HyperScanEmu. No BIOS file is needed. It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| PICTURES, LOWEST | New pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should all be 30. |
| RUN CHECK | A number made from the rules of the scenes and from points of every picture as it was really drawn. **Version 2 has to show `DA3BAA95`** and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, or pictures that the emulator leaves out.

The pictures come from the disc, packed, in up to 1024 colors for each scene. The processor unpacks each one into the hidden picture while the last one shows. The song is a recording that the sound chip plays by itself.

## Where it runs

- A full run on a computer gave the right number at full speed, with every picture right, in HyperScanEmu (newest source of 2026-12-29).
- Version 2 is much lighter than version 1: on the same computer the emulator ran it at twice the full speed, and version 1 at 0.7 times.
- Version 2 has not been run on a handheld or a real console yet.

## Versions

- **2:** the new PurMark show, with the song. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, letters, scenes, cats, band and pictures were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Mattel.

- **Music:** "RIFFAGE" by go-on-git-boy, under the same license.
- **The microphone's voice in CROWD:** "Gastric Distress" by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
