# Dreamcast Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Dreamcast Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/dreamcast/Dreamcast%20Benchmark.zip)** (unpacked 3.6 MB, NTSC, 640x480)

In the new look of PurMark, with the cat. Unpack it, copy the folder `Dreamcast Benchmark` to your Dreamcast games and open `Dreamcast Benchmark.gdi`. The three
track files have to stay next to it. No BIOS is needed in Flycast.

It starts by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Before the title
page the screen is dark for a moment while the pictures are calculated.

![The title, the four scenes and the result page](pictures.png)

*The numbers in this picture are from a busy computer, not from a handheld.*

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a wide land, about 150 loudspeakers that bend, a sky that is painted while it plays, two see-through layers of mist |
| RACE | a road that is painted while it plays, cars from many small parts, shadows |
| CROWD | about 130 cats one by one, a breathing wall, see-through smoke, light rays |
| BATTLE | a stage with 4 musicians, 7 cats, 28 loudspeakers, calculated fire, many see-through lights over each other, shadows |

There are no words in the scenes, only a bar that shows how far each one is. Each scene is always 600 steps with one picture for every step, so **60 pictures a second**,
the most a Dreamcast shows. All scenes are equally loud.

**Scores of version 1 and 2 can't be compared with these.** Version 2 made 30 pictures a second.

<details>
<summary><b>How much one picture has</b></summary>

| Sent for one picture | FLIGHT | RACE | CROWD | BATTLE |
|---|---|---|---|---|
| Corners, about | 31,000 | 30,000 | 32,000 | 29,000 |
| Triangles, about | 24,000 | 20,000 | 22,000 | 22,000 |
| Console's processor busy, of 16.7 ms (longest picture) | 16.0 | 15.9 | 16.4 | 16.1 |

</details>

## The result page

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game asks the memory card (VMU) for its clock, which emulators take from the device. So it stays right when the emulator is slow. |
| LOWEST | The fewest pictures in one real second. |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 60.0, unless the emulated console itself is too slow or was slowed down by the emulator. |
| SCORE | 1000 x the geometric mean of REAL FPS / 60 over the four scenes. **1000 is full speed.** |
| LAST TIME, BEST SCORE | Kept on the memory card as a normal save file of 2 blocks ("DC BENCHMARK"). Nothing else on the card is changed. Results of version 2 in that file are replaced. |
| SAME RUN CHECK | A number made from everything that moves by the game's rules. **Version 3 has to show `D4CAB48B`.** Another number means that the emulator calculated something differently. |
| NO CLOCK | There is no memory card in any controller. Then only GAME FPS is known and nothing is kept, so time the run with a watch. |

The file got quieter sounds in CROWD on December 25, 2026. The number and the version stay the same.

**Compare only results of the same version.**

If GAME FPS is below 60, look at Flycast's option "auto SH4 clock". It is on by default and slows the console's processor down when the device is too slow. Then a scene
takes longer, and the music waits in silence for the next one.

## Where it runs

- Run so far only on computers, in Flycast: RetroArch's official x86 core, and an arm64 build with "auto SH4 clock" off. Every run gave the right SAME RUN CHECK and 60.0 GAME FPS in all scenes.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25 with our faster core: score 991 of 1000, 59.1 to 59.5 pictures a second, with the right check number. By calculation it is heavier than version 2 in three of the four scenes. Version 2 had a score of 989 on an Anbernic RG35XX SP,
  with the sped-up Flycast of our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack).
- About one in 30 cold starts of Flycast for x86 stopped before the title page. That happens with version 2 too. Starting again helps.
- A real console would only start it from a device that reads .gdi images. That has not been tried.
- Nobody has listened to it yet. A program compared the sound with the recording.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-sh4-linux-gnu` (13.3.0), `binutils-sh4-linux-gnu`, `gcc-arm-none-eabi` (13.2.1) and `python3`.
This makes the folder `Dreamcast Benchmark` with exactly the game files of the download.
`bash source/build.sh "../Scene 2" -DPART=2` repeats one scene (0 to 3) without an end, for measuring. `-DCOUNT` shows corners and triangles.
To make it harder, change only `source/load.h`.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start code, disc image, cats, stage, pictures and letters were made for this game.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **The microphone's voice:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks:** [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

The compiler adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no conditions for the result). The disc header carries the two
short identification texts that the console asks for. It has no logo and no code of the console's maker.
