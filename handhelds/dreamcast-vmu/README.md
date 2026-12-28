# Dreamcast VMU Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download VMU Benchmark.vms](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/dreamcast-vmu/VMU%20Benchmark.vms)** (46 KB, for the VMU, the Dreamcast's memory card with a display)

It plays by itself, needs no button and no BIOS file, and stays on its result pages.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title, the four scenes and a result page](pictures.png)

## The result pages

The display is small, so three pages take turns.

| Name | Meaning |
|---|---|
| Speed in per cent | **4200 / your measured seconds.** |
| 60.0 beside each scene | Pictures a second in the console's own time, **not the speed of the emulator**. Every scene should show 60.0. |
| SAME RUN, a number and RIGHT | A number made from every byte of the picture, as the display's memory gave it back. **Version 3 has to show `37306001`** and RIGHT. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

- A full run on a computer gave the right number in VeMUlator, without a BIOS file, in a small test frontend. RetroArch wasn't used for this version.
- **Version 3 has not been run on a handheld yet**, nor on a real VMU. It is timed for the emulator, which does one command in every step of the clock. A real VMU would be slower.
- **No dot in the folder names:** the emulator doesn't start the game when a folder on the way to the file has a dot in its name.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program and pictures were made for this game. No logo or program of the console's maker is in it, and the game isn't made or approved by Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license, played as notes by the beeper, three octaves up.
- **The farts** in CROWD follow the loudness of the microphone's voice on the Dreamcast, [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA (CC0).

No library is linked in.

## Versions

- **3:** the PurMark show of the Dreamcast. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
