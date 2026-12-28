# Game Gear Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game Gear Benchmark.gg](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gg/Game%20Gear%20Benchmark.gg)** (4 MB, for the Sega Game Gear)

The same show as the [Dreamcast version](../../consoles/dreamcast/) of PurMark: its scenes, figures, camera, colors, order and timing, drawn as clean pixel art.

It plays by itself, needs no button and stays on its result page.
**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below | 15 new squares of 8 x 8 points in every picture, colors changed in the middle of the picture, the lower part moved line by line, 22 grains of dust |
| RACE | every car is driven by a smaller car, on a tongue between teeth | the same, with a road and teeth that run by changing colors |
| CROWD | the microphone tells the jokes, its stand is the comedian | the same, with flying eyes and an audience that looks around |
| BATTLE | the band plays at its own funeral, kittens hang on the strings | the same, with sparks and 24 springs |

There are no words in the scenes, only a bar that shows how far each one is. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- The camera stands still, only the lower part of the picture sways a little.
- Mist, smoke and beams of light are left out. CROWD has a round spotlight instead.
- In FLIGHT the ground stands still.
- After a quick movement it takes some pictures until all squares are new.
- The recorded music is made with the three tone channels, set anew 131 times a picture.

</details>

## The result page

| Name | Meaning |
|---|---|
| Your speed | The small screen has no room for it. **Speed in per cent = 4200 / your measured seconds.** |
| FPS, LOW | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number that shows whether every run is the same. **Version 3 has to show `9FF224F3`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 3 has new scenes, so its numbers can't be compared with those of older versions.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in PicoDrive (x86 and arm64), Genesis Plus GX, Gearsystem and SMS Plus GX.
- By calculation an Anbernic RG35XX SP needs 4 % of one processor core for it, with PicoDrive.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number.
- Gearsystem plays it much louder than PicoDrive, so turn it down there.
- The file is larger than any cartridge of its time. An emulator with a limit of 1 MB can't start it.
- It is made for 60 pictures a second. At 50 (Europe) the seconds and the music are wrong.
- Nobody has listened to it yet, and it has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`sh ../../consoles/sms/source/build.sh gg "Game Gear Benchmark.gg"` on Ubuntu 24.04 with `sdcc` (4.2) and `python3`. This gives exactly the file above. The source is in the folder of the [Master System Benchmark](../../consoles/sms/).
The pictures and the music are finished files in the source. To make it harder, change only `source/load.h`.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

The cartridge contains the words "TMR SEGA", the mark that the console looks for. It is plain text.
One part by others is linked into it: helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
