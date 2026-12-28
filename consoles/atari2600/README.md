# Atari 2600 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari 2600 Benchmark.a26](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/atari2600/Atari%202600%20Benchmark.a26)** (512 KB, for the Atari 2600)

The same show as the [Dreamcast version](../dreamcast/) of PurMark, as far as this console can: the same scenes, figures, places, colors, order and timing. The figures are drawn for this console, with clear shapes and flat colors.

It plays by itself, needs no button and no system file, and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens |
|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below, comes closer, loudspeakers come past |
| RACE | cars driven by smaller cars, on a tongue between teeth |
| CROWD | the microphone tells the jokes, its stand is the comedian, the laughter walks in, the hall bounces and opens its eyes |
| BATTLE | the band plays at its own funeral, 7 kittens on the strings, eye screens, fire, candles |

All four scenes make **60 new pictures a second** (version 2 made only 6 in BATTLE), with the console's own 128 bytes of memory. There are no words in them, only a bar that shows how far each one is.
Each scene always has the same steps, whatever the speed.

The music is a real recording, written to the sound chip between the lines of the picture, 7850 numbers a second. It hisses, the chip can't do better. The result page is silent.

<details>
<summary><b>What the console can't do like the Dreamcast</b></summary>

- It has no picture memory. Each line is set anew: 2 figures of 8 points, 2 small lines, a ball and a background of 40 blocks. So shapes are flat and edges coarse.
- FLIGHT has one string and fewer loudspeakers, and the right half of the land mirrors the left.
- RACE has two stacks of cars.
- CROWD has no light beams and no mist. In BATTLE the stage stands still.
- The title page is black instead of dark purple.

</details>

Small black marks at the left edge come from the console's way to move figures. That isn't a fault.

## The result page

- **Speed in per cent = 4206 / your measured seconds.** 42 seconds are 100 %.
- **The 60s** are fixed numbers. The console draws while the picture is sent, so it can't be late.
- **SAME RUN:** a number made from everything that moves. **Version 3 has to show `E0BCDC5F`** and RIGHT. WRONG means that the emulator calculated something differently.

The file was corrected on December 25, 2026: quieter sounds in CROWD, and faults in the first pictures of three scenes are gone. The number and the version stay the same.

**Compare only results of the same version.** Version 3 has new scenes, so its numbers can't be compared with those of older versions.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs on a computer gave the right number and 60 pictures a second in Stella 2014 (RetroArch's official x86 and arm64 cores) and in Stella 8 (official x86 core).

- By calculation an Anbernic RG35XX SP needs 11 to 14 % of one processor core for it. **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second. Version 2 ran there at full speed, with the right check number.
- It has not been run on a real console, and nobody has listened to it yet.
- The cartridge type is 3E with 512 KB. Stella knows it, other emulators weren't tried.
- It is made for 60 pictures a second (America, Japan).

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Atari 2600 Benchmark.a26"` on Ubuntu 24.04 with cc65 (2.19) and python3 with numpy, scipy and Pillow. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by Atari.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
