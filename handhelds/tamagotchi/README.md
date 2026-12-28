# Tamagotchi Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Tamagotchi Benchmark.b](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/tamagotchi/Tamagotchi%20Benchmark.b)** (12 KB, a program for the first Tamagotchi (P1, 1996))

In RetroArch with the core TamaLIBretro, open `Tamagotchi Benchmark.b`. No other file is needed. It takes the place of the toy's own program, which isn't in this download.

It plays by itself, needs no button, and stays on its result pages.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title, the four scenes and a result page](pictures.png)

## The result pages

The display is small, so five pages take turns.

| Name | Meaning |
|---|---|
| Speed in per cent | **4200 / your measured seconds.** |
| RIGHT and a number | A number made from the toy's own sums. **Version 2 has to show `904C9ECB`** and RIGHT. Another number means that the emulator calculated something differently. |
| FPS | Pictures a second in the toy's own time, **not the speed of the emulator**. Every scene should show 6.1. |

**Compare only results of the same version.** It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

- A full run on a computer gave the right number in TamaLIBretro. No other emulator was tried.
- **Version 2 has not been run on a handheld yet**, nor on a real Tamagotchi.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program and pictures were made for this game. No logo or program of the maker is in it, and the game isn't made or approved by Bandai.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license, played as notes by the buzzer.

No library is linked in.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).
