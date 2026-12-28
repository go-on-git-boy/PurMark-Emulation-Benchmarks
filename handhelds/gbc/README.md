# Game Boy Color Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game Boy Color Benchmark.gbc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gbc/Game%20Boy%20Color%20Benchmark.gbc)** (8 MB, for the Game Boy Color only)

The same show as the [Dreamcast version](../../consoles/dreamcast/) of PurMark: its scenes, figures, camera, colors, order and timing, drawn as clean pixel art.

It plays by itself, needs no button and stays on its result page.
**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below | 600 pictures drawn beforehand, sent while they are shown: 144 of 360 squares are new in every picture |
| RACE | every car is driven by a smaller car, on a tongue between teeth | the same, with a fast road |
| CROWD | the microphone tells the jokes, its stand is the comedian | the same, with a full audience |
| BATTLE | the band plays at its own funeral, kittens hang on the strings | the same, with light and fire |

There are no words in the scenes, only a bar that shows how far each one is. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- **The pictures were drawn on a computer, with the program of the Dreamcast version.** The console has no 3D. So this game measures copying, tiles, sprites and sound, not 3D calculation.
- 160 x 144 points. Every material has one color in three steps of light. Fur, wood and smoke are left out.
- Four colors in each square of 8 points. Strong orange and red look paler than on the Dreamcast in Gambatte, because it imitates the console's screen.
- At most 34 sparks at once, the Dreamcast has 96.
- No score and no last result: the cartridge has no save memory.
- The picture is black for a quarter of a second between two scenes.
- The recorded music has some hiss (18396 numbers a second).

</details>

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 59.7 and 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN | A number that shows whether every run is the same. **Version 2 has to show `8B5C3131`**, the same as SHOULD BE below it. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 2 has new scenes, so its numbers can't be compared with those of older versions.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- **It runs only in emulators that start without the console's own start program (boot ROM).** That program looks for the maker's logo in the cartridge, and this file leaves the logo out on purpose, because it isn't ours. A real console refuses it for the same reason.
- Full runs on computers gave the right number and full picture rate in Gambatte (x86 and arm64), SameBoy, Gearboy, mGBA and VBA-M.
- By calculation an Anbernic RG35XX SP needs about 23 % of one processor core for it, with Gambatte.
- **Version 2 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 59.7 pictures a second. Version 1 ran on an Anbernic RG35XX SP at full speed, with the right check number.
- mGBA plays it much louder than the others, so turn it down there.
- Nobody has listened to it yet.

<details>
<summary><b>Build</b></summary>

`bash ../gb/source/build.sh OUTFOLDER` on Ubuntu 24.04 with `gcc`, `python3`, `python3-numpy`, `python3-scipy` and `python3-pil`. It makes the Game Boy and the Game Boy Color file, exactly the ones for download. The source is in the folder of the [Game Boy Benchmark](../gb/).
Another compiler or kind of processor can round differently. Then the check number is another one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
