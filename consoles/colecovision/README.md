# ColecoVision Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ColecoVision Benchmark.col](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/colecovision/ColecoVision%20Benchmark.col)** (1 MB, for the ColecoVision)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, figures, places, order and timing, in the console's 15 colors with dark outlines, at 60 pictures a second in every scene (version 2: 7.5 to 60).

It plays by itself, needs no button, and stays on its result page.

**The emulator needs the console's start program in its system folder** (`colecovision.rom` for Gearcoleco, `coleco.rom` for JollyCV). It is copyrighted and **not in this download**. We ran the game only with a small start program of our own (`source/mkstart.py`). **It is untested with the original.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens |
|---|---|
| FLIGHT | a cat falls upward out of its own mouth |
| RACE | every car is driven by a smaller car, on a tongue |
| CROWD | the microphone tells the jokes, the comedian is its stand |
| BATTLE | the band plays at its own funeral, cats hang on the strings |

There are no words in the scenes. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- 15 fixed colors, two in each row of 8 points. The orange cat is yellow and red-brown, and the title's purple background is black.
- No mist, smoke, light beams, soft shadows or gradients.
- The drawings change 10 times a second (sparks, check number and sound 60). Where too much changes at once, parts follow a picture later.
- The music is the song as notes for the sound chip, not the recording.

</details>

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | **4193 / your measured seconds.** 100 is full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 58 to 60. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 3 has to show `79F81EA7`.** Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in Gearcoleco 1.8.3 (x86 and arm64) and JollyCV 2.1.0 (x86), each with our own start program.
- By calculation an Anbernic RG35XX SP needs 13 to 14 % of one processor core for it.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode: full speed, with the right check number, 60 pictures a second. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number, with our own start program.
- Nobody has listened to it yet, and it has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`cd source/tms && EXPECT=0x79F81EA7 python3 pack.py OUTPUT.col` on Ubuntu 24.04 with sdcc (4.2), python3, numpy and Pillow. It packs the ready drawings that come with the source and gives exactly the file above. `source/render` draws them again; on another processor the pictures can come out a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by Coleco.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** pitch and loudness taken from [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into it: the small helper routines of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
