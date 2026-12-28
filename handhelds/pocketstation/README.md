# PocketStation Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PocketStation Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/pocketstation/PocketStation%20Benchmark.zip)** (16 KB, for the PocketStation, the PlayStation's memory card with a display)

1. Unpack it and copy `PocketStation Benchmark.mcr` to your PocketStation games. It is a memory card with only this game on it.
2. The emulators ask for the console's BIOS under the name `pocketstation.bin` in their system folder. **Our `pocketstation.bin` can take its place for this game.** It is a small start program of our own, without any part of the maker's. It can't replace the real one for other games.

**If you already have a `pocketstation.bin` there, keep a copy of it first.** The game is untested with the console's own BIOS.

It plays by itself, needs no button, and stays on its result pages.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and a result page](pictures.png)

## The result pages

The display is small, so three pages take turns.

| Name | Meaning |
|---|---|
| Speed in per cent | **4200 / your measured seconds.** |
| 32 beside each scene | The fewest pictures a second in that scene, in the console's own time, **not the speed of the emulator**. Every scene should show 32. |
| RIGHT and a number | A number made from every picture, as the display's memory gave it back. **Version 3 has to show `343AC4DB`** and RIGHT. Another number means that the emulator calculated something differently. |

**Compare only results of the same version**, and with the same settings of the emulator. It can't show pictures that the emulator leaves out.

## Where it runs

- A full run on a computer gave the right number in RetroArch's x86 cores Pokket and PokketStation, with our start program, in a small test frontend. RetroArch itself wasn't used for this version.
- **Version 3 has not been run on a handheld yet**, nor on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program and pictures were made for this game. No logo or program of the console's maker is in it, and the game isn't made or approved by Sony.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license, played as notes with three voices and drum noise, two octaves up.
- **The farts** in CROWD are made by the game, quieter than the music, and follow the loudness of the microphone's voice on the Dreamcast.

No library is linked in except GCC's division routine.

## Versions

- **3:** the PurMark show of the Dreamcast. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
