# P/ECE Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download P-ECE Benchmark.pfi](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/p-ece/P-ECE%20Benchmark.pfi)** (512 KB, for emulators of Aquaplus' P/ECE)

**Only for emulators: don't write this file into a real P/ECE.** It is a picture of the console's whole memory, so it would replace the console's system, and the game doesn't switch a real display on.

No system file is needed, because the game starts instead of the console's system.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **46 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED % | **Speed in per cent = 4200 / your measured seconds.** |
| LOWEST FPS | The fewest pictures in one second of each scene, in the console's own time, **not the speed of the emulator**. They should be 60 in every scene. |
| CHECK | Made from every point of every picture. **Version 3 has to show `114B6128`**, and "right". Another number means that the emulator calculated something differently. |

**Compare only results of the same version**, and with the same settings of the emulator. It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- A full run on a computer gave the right number, in piece-emu 0.3 as a libretro core built for x86 from its source, and in that core with our [speed changes](https://github.com/go-on-git-boy/h700-core-pack).
- **Version 3 has not been run on a handheld yet**, nor on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. The game isn't made or approved by Aquaplus.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).

No library is linked in.

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
