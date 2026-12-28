# PlayStation Benchmark, version 6

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PlayStation Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps1/PlayStation%20Benchmark.zip)** (unpacked 12 MB, NTSC, 320x240)

For the first PlayStation. The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, places, cameras, figures, colors and timing. Unpack it, copy the folder `PlayStation Benchmark` to your PlayStation games
and open `PlayStation Benchmark.cue`. The `.bin` file has to stay next to it. PCSX-ReARMed needs no BIOS file.

`PlayStation Benchmark.exe` is the same program as a single file, for emulators that don't start the disc. It has no music track and plays simple tunes instead.

It plays by itself, needs no button and no memory card and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to
the result page.** The console has no clock that shows the real time, so the game can't know how long a run really took.

![The title, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a cat falls upward out of its own mouth, over and over | a land of loudspeakers in 14 rows, a chain of up to 6 heads with bent necks, 7 strings, film |
| RACE | every car is driven by a smaller car, on a tongue between teeth | bent road, 45 pairs of teeth, 6 towers of up to 4 cars, a walking finish line, film |
| CROWD | the microphone tells the jokes, the comedian is its stand | 13 rows of cats, a lit wall, waving curtains, beams of light, smoke |
| BATTLE | the band plays at its own funeral, seven cats hang on the strings of a guitar as tall as a church | 4 musicians, 7 cats, a wall of loudspeakers, 12 moving beams, flames, candles, 4 screens of film |

There are no words in the scenes, only a bar that shows how far each one is. All four make **60 pictures a second**. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What is simpler than on the Dreamcast</b></summary>

- 320 x 240 points instead of 640 x 480, and no smoothing.
- Cars, musicians and kittens have fewer corners. Only the first 4 rows of the audience have fur.
- 14 rows of loudspeakers instead of 17.
- Shadows are soft patches, except on the ground.
- The small eyes that fly through CROWD are missing.
- The result page has no score, because the console has no clock that shows the real time.

</details>

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED SECONDS | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. |
| YOUR SPEED | **Speed in per cent = the number on the page / your measured seconds.** |
| PS1 FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. The goal is 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 6 has to show `DF0A76C1`.** It is white when it is right and red when it isn't. Another number means that the emulator calculated something differently. |

The file got quieter sounds in CROWD on December 25, 2026. The number and the version stay the same.

**Compare only results of the same version.** Version 6 has new scenes, so its numbers can't be compared with those of older versions.

## Where it runs

All these full runs were made on computers and gave the right SAME RUN CHECK:

| Emulator | PS1 FPS | Full speed |
|---|---|---|
| PCSX-ReARMed, x86 | 60, 60, 60, 60 | 42.0 seconds |
| PCSX-ReARMed, arm64, as on most handhelds | 60, 60, 60, 60 | 42.0 seconds |
| SwanStation, x86 | 60, 60, 60, 60 | |
| Beetle PSX, x86, with the `.exe` | 60, 60, 60, 60 | |

- By calculation an Anbernic RG35XX SP needs 20 to 25 % of one processor core for it. **Version 6 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second. Version 3 ran there at full speed, with the right check number. Nobody has listened to version 6 yet.
- It has not been run on a real PlayStation.
- The disc doesn't have the license text and boot picture of the console's maker, because those are copyrighted. An unchanged console refuses such a disc,
  and so may emulators that use an original BIOS. Use the `.exe` there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTDIR` on Ubuntu 24.04 with the packages `gcc-mipsel-linux-gnu` (12), `python3`, `python3-numpy` and Pillow. This gives exactly
the three files in the zip. `-DPART=2` repeats one scene (0 to 3) without an end, for measuring, and `-DHARD=200` puts more in every scene.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, the cat, the scenes, film and music were made for this game. Some models, surfaces and sounds are from others and in the public domain (CC0): [list](source/SOURCES.md).
No library is linked into it.
