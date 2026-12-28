# Intellivision Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Intellivision Benchmark.rom](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/intellivision/Intellivision%20Benchmark.rom)** (86 KB, for the Intellivision)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, figures, places, order, timing and title, drawn as the console's own pixel art, at 60 pictures a second in every scene (version 2: 30, 20, 30 and 12).

It plays by itself, needs no button and stays on its result page.
The file is a `.rom` file ("Intellicart" format), version 2 was a `.int` file.

**The emulator needs `exec.bin` and `grom.bin`, copyrighted start programs of the console, in the system folder. They are not in this download.** We ran the game only with a small start program of our own (`source/intv/mkstart.py`). **It is untested with the originals.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below | 60 drawings of the chain with up to 27 new signs and 5 figures each, loudspeakers that move by themselves |
| RACE | every car is driven by a smaller car, on a tongue between teeth | 60 drawings of the cars with up to 24 new signs and 5 figures each |
| CROWD | the microphone tells the jokes, its stand is the comedian | the microphone cat, the audience, a large figure of two |
| BATTLE | the band plays at its own funeral, kittens jump | 7 kittens as figures, 4 players, flames, eyes |

There are no words in the scenes, only a bar that shows how far each one is. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- Two colors for each square of 8 by 8 points, one of them from only 8 colors. So flat colors and square edges at some outlines.
- The ground is orange red, the sky purple, and the red car is orange.
- The chain and the cars get a new drawing 6 times a second. What stands moves in small loops, and the camera stands still.
- The kittens have no strings, and all share two poses.
- No mist, smoke, light beams, shadows or flying eyes, one spark at a time.
- "VERSION 3" is written "V3".
- **The music is the song RIFFAGE as notes** for the sound chip, not the recording.

</details>

## The result page

| Name | Meaning |
|---|---|
| SPEED | **Speed in per cent = 4193 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 3 has to show `5099F4B1`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on a computer gave the right number and 60 pictures a second in FreeIntv 1.2 (x86 and arm64). No other emulator was tried.
- By calculation an Anbernic RG35XX SP needs 6 % of one processor core for it.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode: full speed, with the right check number, 60 pictures a second. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number, with our own start program.
- Nobody has listened to it yet, and it has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`bash source/intv/all.sh "Intellivision Benchmark.rom"` on Ubuntu 24.04 with `gcc`, `python3`, `python3-numpy` and `python3-pil`, in about 2 minutes.
The pictures are calculated anew, and that depends on the processor. On our second computer the file differed in 10,122 of its 87,609 bytes.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by the owners of the Intellivision.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0). Only their pitch and loudness, played by the console.
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
