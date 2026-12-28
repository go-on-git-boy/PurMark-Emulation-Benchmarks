# PSP Benchmark, version 4

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PSP Benchmark.iso](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/psp/PSP%20Benchmark.iso)** (7.8 MB)

The same show as the [Dreamcast version](../../consoles/dreamcast/) of PurMark: its scenes, figures, camera, movements, lights and shadows, at 60 pictures a second in every scene. The picture is wider, so a little more can be seen at the left and right.

It starts by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

![The title page, the four scenes and the result page](pictures.png)

*The speeds in this picture are from a slow computer without a graphics chip, not from a handheld.*

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below | 95,000 triangles a picture: land, loudspeakers that bend, a sky painted while it plays, mist |
| RACE | every car is driven by a smaller car, on a tongue between teeth | 73,000 triangles: a road calculated anew for every picture, see-through drool, shadows |
| CROWD | the microphone tells the jokes, its stand is the comedian | 69,000 triangles: a hall of cats turned and lit by the processor, waving curtains, smoke, light rays |
| BATTLE | the band plays at its own funeral, kittens hang on the strings | 91,000 triangles: 4 musicians, a wall of loudspeakers, calculated fire, 12 lights, shadows |

In every scene the console's vector unit also calculates how up to 480 sparks, drops and specks of dust push each other.
Each scene is always 600 steps with one picture each, whatever the speed. There are no words in the scenes, only a bar that shows how far each one is.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game writes a small file to the memory stick and reads its date, which emulators take from the device. So it stays right when the emulator is slow. |
| LOWEST | The fewest pictures a second in one step of that date (2 seconds). |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 60.0, unless the emulated console itself is too slow for the scene. |
| SCORE | 1000 x the geometric mean of REAL FPS / 60 over the four scenes. 1000 is full speed. |
| LAST TIME, BEST SCORE | Kept on the memory stick in `PSP/SAVEDATA/BNCH00001`. |
| SAME RUN CHECK | A number made from everything that moves by the game's rules. **Version 4 has to show `CE5F94FC`.** Another number means that the emulator calculated something differently. |
| NO CLOCK | The file dates don't move. Then only GAME FPS is known, so time the run with a watch. |

**The file date moves in steps of 2 seconds, so REAL FPS can be a few percent off in each scene.** To compare emulators that are close to each other, do several runs.

**Compare only results of the same version.** Version 4 has new scenes, so its numbers can't be compared with those of older versions.

It can't show pictures that the emulator leaves out, or how much speed is to spare while the speed limit is on.

## Where it runs

- Three full runs on computers in PPSSPP (RetroArch's PSP core), two as an x86 and one as an arm64 program, gave the right number and 60.0 GAME FPS in every scene.
- **Version 4 ran on an Anbernic RG35XX SP** on 2026-12-25 with our faster core: score 976 of 1000, 56.1 to 59.8 pictures a second, with the right check number. By calculation the emulator needs 72 to 89 % of one processor core of an Anbernic RG35XX SP, with our [faster core](https://github.com/go-on-git-boy/h700-core-pack), and 20 to 29 % of another one. Version 3 needed 92 to 120 % by the same method. The time of the graphics chip isn't in these numbers.
- Version 2 scored 983 on that handheld with our faster core, 98 to 99 % speed in every scene.
- The emulated console is busy for 13 to 16 of the 16.7 milliseconds of a picture. A real PSP may be slower than that.
- Nobody has listened to it yet, and it has not been run on a real PSP. The program isn't signed, so a real PSP would only start it with custom firmware.
- Use the .iso. PPSSPP treats a bare .elf or .pbp as home-made software and then also imitates the console's second processor.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "PSP Benchmark.iso"` on Ubuntu 24.04 with the packages `gcc-mipsel-linux-gnu` (12.4.0), `binutils-mipsel-linux-gnu`, `gcc`, `ffmpeg`, `python3`, `python3-numpy` and `python3-pil`. This gives exactly the file above.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No libraries are used, and nothing from the PSP development kits. The game isn't made or approved by Sony.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
