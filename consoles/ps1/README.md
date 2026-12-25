# PlayStation Benchmark, version 5

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PlayStation Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps1/PlayStation%20Benchmark.zip)** (unpacked 11.4 MB, NTSC, 320x240)

For the first PlayStation. The first game in the new look of PurMark, with the cat. Unpack it, copy the folder `PlayStation Benchmark` to your PlayStation games
and open `PlayStation Benchmark.cue`. The `.bin` file has to stay next to it. PCSX-ReARMed needs no BIOS file.

`PlayStation Benchmark.exe` is the same program as a single file, for emulators that don't start the disc. It has no music track and plays simple tunes instead.

It plays by itself, needs no button and no memory card and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to
the result page.** The console has no clock that shows the real time, so the game can't know how long a run really took.

![The title, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a cat falls upward out of its own mouth | a wide land with haze, a tower of cats, 5 flying ones with trails, clouds, 150 sparks |
| RACE | every car is driven by a smaller car, on a tongue | 32 pieces of road, 8 stacks of 3 cars, a mirror that draws the road again, 120 sparks |
| CROWD | the microphone tells the jokes, the comedian is its stand | 71 heads that turn and jump, lit walls and curtains |
| BATTLE | the band plays at its own funeral, seven cats hang on the strings | 7 cats, 4 musicians, 7 dancers, bent strings, beams of light |

There are no words in the scenes, only a bar that shows how far each one is. FLIGHT, RACE and BATTLE also show a film that the console's video unit unpacks. Each scene always has the same steps, whatever the speed.

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED SECONDS | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. |
| YOUR SPEED | **Speed in per cent = the number on the page / your measured seconds.** |
| PS1 FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. The goal is 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 5 has to show `C256355F`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 5 has new scenes, so its numbers can't be compared with those of version 4 or before.

## Where it runs

All these full runs were made on computers and gave the right SAME RUN CHECK:

| Emulator | PS1 FPS | Full speed |
|---|---|---|
| PCSX-ReARMed, x86 | 60, 60, 60, 60 | 42.0 seconds |
| PCSX-ReARMed, arm64, "PSX CPU Clock Speed" on 100 (measured just before the last small change) | 60, 60, 60, 60 | 42.0 seconds |
| PCSX-ReARMed, arm64, as it comes | 56, 60, 50, 58 | 43.8 seconds |
| SwanStation, x86 | 60, 60, 60, 60 | |
| Beetle PSX, x86, with the `.exe` | 60, 60, 60, 60 | |

- **In PCSX-ReARMed for ARM, so on most handhelds, the emulated processor runs slower than the real one by default.** That is why three scenes stay below 60 there.
  The core option "PSX CPU Clock Speed" on 100 gives 60 everywhere, but the makers of the core warn that it can cause faults in other games.
- By calculation an Anbernic RG35XX SP needs 17 to 19 % of one processor core for it. **Version 5 has not been run on a handheld yet.** Version 3 ran there at full speed, with the right check number.
- It has not been run on a real PlayStation.
- The disc doesn't have the license text and boot picture of the console's maker, because those are copyrighted. An unchanged console refuses such a disc,
  and so may emulators that use an original BIOS. Use the `.exe` there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTDIR` on Ubuntu 24.04 with the packages `gcc-mipsel-linux-gnu` (12), `python3`, `python3-numpy` and Pillow. This gives exactly
the three files in the zip. `-DPART=2` repeats one scene (0 to 3) without an end, for measuring, and `-DHARD=200` puts twice as much in every scene.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, the cat, the scenes, film and music were made for this game. Some models, surfaces and sounds are from others and in the public domain (CC0): [list](source/SOURCES.md).
No library is linked into it.
