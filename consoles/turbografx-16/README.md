# TurboGrafx-16 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TurboGrafx-16 Benchmark.pce](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/turbografx-16/TurboGrafx-16%20Benchmark.pce)** (2.5 MB, for the TurboGrafx-16 / PC Engine)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, figures, camera, colors, order and timing, drawn as clean pixel art, at 60 pictures a second in every scene (version 2: 20 to 60).

It plays by itself, needs no button and no BIOS, and stays on its result page.
**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The console has no clock that shows the real time, so the game can't know how long a run really took. At full speed it takes 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a cat falls upward out of its own mouth | new background tiles in every step, every pair of lines moved by itself, a tower of cats from sprites with new pictures all the time |
| RACE | every car is driven by a smaller car, on a tongue | every pair of lines moved by itself for the bumps, stacks of cars from up to 60 sprites |
| CROWD | the microphone tells the jokes, the comedian is its stand | the audience and the light change six times a second, 26 specks of dust and eyes |
| BATTLE | the band plays at its own funeral, cats hang on the strings | fire, light beams, musicians and cats drawn anew all the time, a camera that sways line by line |

There are no words in the scenes. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- No smoke and no fine shading, light in three steps, light beams only behind the band.
- The background gets a new picture 6 to 10 times a second (FLIGHT, CROWD) or 3 to 6 times (BATTLE), and moves 60 times a second in between.

</details>

## The result page

| Name | Meaning |
|---|---|
| SCORE | **42.1 x 1000 / your measured seconds.** 1000 is full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 3 has to show `4706CEC7`.** Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in Beetle PCE Fast, Beetle PCE, Beetle SuperGrafx and Geargrafx (x86), and in Beetle PCE Fast for arm64.
- An emulator has to know the 2.5 MB card with switched memory. It is recognised by its size.
- By calculation an Anbernic RG35XX SP needs 13 to 14 % of one processor core for it, with Beetle PCE Fast.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode: full speed, with the right check number, 60 pictures a second. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number.
- The console shows at most 16 sprites in one line. Where many figures meet, a part of a far one can be missing.
- Nobody has listened to it yet, and it has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/make.sh OUTPUT-FOLDER` on Ubuntu 24.04 with `gcc` and `g++` (with `-m32`), `python3`, `python3-numpy`, `python3-pil` and `ffmpeg`.
`LLVM_MOS` has to be the folder of the llvm-mos compiler (clang 24.0.0git, commit 5421e27). It works in `/tmp/k` and needs a processor of the x86-64-v3 level. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, stage, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by NEC or Hudson.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
