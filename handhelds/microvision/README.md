# Microvision Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Microvision Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/microvision/Microvision%20Benchmark.bin)** (1 KB, a cartridge for the Milton Bradley Microvision (1979), the kind with an Intel 8021 processor)

No start file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

The pictures are MAME's. The title shows "Pur", then "Mark".

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| The two rows of 4 digits | A number made from every point of every picture. **Version 2 has to show `9689` and `19C7`.** Another number means that the emulator calculated something differently. |
| FPS | There is no room for them. The program always makes 12.2 steps a second in the console's own time. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## What is different from the other consoles

The console has 1,024 bytes for the whole program and 16 by 16 points that are on or off. The order, the lengths and the four scenes are the same, drawn as a few shapes each.

- No words but the name on the title and the number on the result page: no console name, no other lines, no scores.
- No bar that shows how far a scene is. No candles, loudspeaker walls, sky or camera moves in BATTLE, and two kittens and two screens instead of seven and four.
- A short riff of eight notes for the title and for each scene, on the beeper. No farts: the beeper has no volume, so they could not be quiet.
- MAME shows 15 of the 16 rows and columns (the top row and the left column stay empty), so the game draws only into those.

## Where it runs

Full runs in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame microvsn -cart "Microvision Benchmark.bin"
```

**Version 2 has not been run on a handheld yet**, nor on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program and pictures were made for this game. No logo or program of the maker is in it, and the game isn't made or approved by Milton Bradley.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license, a few of its notes played by the beeper.

No library is linked in.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).
