# Videopac+ G7400 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Videopac+ G7400 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/videopac-plus/Videopac%2B%20G7400%20Benchmark.zip)** (20 KB, a cartridge of 24 KB for the Philips Videopac+ G7400, with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `own-g7400.bin`, the same file as in version 1.

- **You have no `g7400.bin`:** put ours into the emulator's system folder and name it `g7400.bin`.
- **You have a real `g7400.bin`: don't replace it.** The game asks it only for the start and the interrupts, but it is untested with the real file, and O2EM then shows other shades of the colors.

In RetroArch use the core O2EM and set its option "Emulated Hardware" to "Videopac+ G7400 (European)", then start `Videopac+ G7400 Benchmark.bin`. It plays by itself, needs no button, and stays on its result page.

For the older console there is the [Odyssey 2 Benchmark](../odyssey2/).

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| LOWEST PICTURES | The fewest new pictures in one second of the console's own time, **not the speed of the emulator**. It should be 12 in every scene. |
| SAME RUN CHECK | A number made from the bytes that the program reads for its drawings. **Version 2 has to show `CC5EFE11`** and "AS IT SHOULD BE". Another number means that the emulator read or calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The scenes are drawings made from up to 192 signs of our own and the console's built-in ones, on its second picture chip. The parts that move get new signs 12 times a second. The stars, sparks and small cats are the four figures of the first picture chip and move 50 times a second.

## Where it runs

- Full runs on a computer gave the right number at full speed, with every drawing right, in the core O2EM 1.18, with our own start file. No other emulator was tried with version 2: the cartridge switches its 24 KB the way O2EM does it for its largest simple cartridges.
- Version 2 has not been run on a handheld or a real console yet.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band and pictures were made for this game. The letters are the console's own, asked from its chip. No logo or program of the console's maker is in it, and the game isn't made or approved by Philips.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
