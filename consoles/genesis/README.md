# Genesis Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Genesis Benchmark.gen](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/genesis/Genesis%20Benchmark.gen)** (4 MB, for the Sega Genesis / Mega Drive)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, figures, camera, colors, order and timing, drawn as clean pixel art, at 60 pictures a second in every scene (version 2: 12 to 60).
If your emulator wants another ending, rename the file to `.md` or `.bin`. The content is the same.

It plays by itself, needs no button and stays on its result page.
**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below | a large film of cats, land renewed row by row, loudspeakers in perspective, heads with seven strings each, drawn point by point |
| RACE | every car is driven by a smaller car, on a tongue between teeth | a road bent anew on every line, with an interrupt before each line, six towers of cars, two rows of teeth |
| CROWD | the microphone tells the jokes, its stand is the comedian | rows of cats that move line by line, curtains by turning colors, light and smoke by the console's highlight |
| BATTLE | the band plays at its own funeral, kittens hang on the strings | seven strings with kittens drawn point by point, four screens and fire renewed all the time, eight beams |

There are no words in the scenes, only a bar that shows how far each one is. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- The figures are pictures taken from the Dreamcast models, with flat colors and dark outlines.
- The beams of light in BATTLE are made of dots.
- The result page has no score and no last result, because the cartridge has no clock and no save memory.

</details>

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED | How long the run took in the console's own time: 42.0 seconds. A slow emulator doesn't change this number. |
| YOUR SPEED | **Speed in per cent = 4207 / your measured seconds.** |
| GENESIS FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 3 has to show `C4B9B7E0`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 3 has new scenes, so its numbers can't be compared with those of older versions.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in PicoDrive (x86 and arm64), Genesis Plus GX and BlastEm.
- By calculation an Anbernic RG35XX SP needs 10 to 12 % of one processor core for it, with PicoDrive.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number.
- It is made for 60 pictures a second. At 50 (Europe) it runs slower, and the seconds are wrong.
- Nobody has listened to it yet, and it has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`FAST=1 bash source/build.sh "Genesis Benchmark.gen"` on Ubuntu 24.04 with `gcc`, `gcc-m68k-linux-gnu` (13), `sdcc` (4.2), `python3`, `python3-numpy` and `python3-pil`. This gives exactly the file above.
Without `FAST=1` it draws all pictures anew. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked into it. The head of the cartridge contains the words "SEGA MEGA DRIVE", the console's mark for a cartridge. It is plain text.
