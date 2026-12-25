# N64 Benchmark, version 4

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download N64 Benchmark.z64](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/n64/N64%20Benchmark.z64)** (1 MB, NTSC)

It starts by itself, needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page
to the results.

![The title page, the four scenes and the result screen](pictures.png)

*The numbers in this picture are from a busy computer, not from a handheld.*

<details>
<summary><b>New in version 4</b></summary>

The one run is heavier again, because version 3 ran at 99 to 100 % speed on an Anbernic RG35XX SP. **Scores of the older versions can't be compared with these.**

- Figures with round parts, trees made of three crossed pictures, 480 stones, and shadows of clouds that move over the land.
- WORLD is seen a third farther, and CROWD has 900 trees instead of 420.

</details>

## The scenes

Each scene is always 300 steps of the game with one picture each, made for 30 pictures a second, whatever the speed. After them
the scene stands still for half a second.

| Scene | What it loads |
|---|---|
| WORLD | a large textured landscape of 32,768 triangles with fog and moving cloud shadows, 900 trees with cut-out leaves, 480 stones, 16 figures that follow the ground, 12 cloths |
| CROWD | 36 figures of 15 round parts each that chase and hit each other and look for ways over a grid, 80 sparks, 12 cloths, 900 trees, 480 stones |
| EFFECTS | 52 large see-through flames over each other, 250 glowing sparks, 16 figures, 200 trees, 480 stones |
| SPLIT | the world drawn four times a picture, in four small views, 240 trees, 480 stones, 8 figures |

All scenes play 24 voices of packed sound, and draw lit, textured triangles with a depth buffer.

## The result screen

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game reads the clock that some N64 cartridges have. Emulators give it the device's own time, so it stays right when the emulator is slow. |
| LOWEST | The fewest pictures in one real second. |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 30.0, unless the emulated console itself is too slow for the scene. |
| SCORE | 1000 x the geometric mean of REAL FPS / 30 over the four scenes. 1000 is full speed. More is only possible without the emulator's speed limit. |
| LAST TIME, BEST SCORE | Kept in the cartridge's save memory, and also shown on the title page of the next run. |
| SAME RUN CHECK | A number made from the positions of all figures and sparks at the end of every scene. **Version 4 has to show `CEA9C1DC`.** Another number means that the emulator calculated something differently. |
| NO CLOCK | The emulator doesn't have the cartridge clock. Then only GAME FPS is known, so time the run with a watch. |

The scenes stay the same within a version, so **compare only results of the same version.**

It can't show pictures that the emulator leaves out, or how much speed is to spare while the speed limit is on.

## Where it runs

- It needs an emulator that imitates the graphics and sound microcode (called HLE, the usual setting). With exact microcode (LLE)
  and on a real console there is no picture, because the game has no microcode of its own.
- Run on computers in Mupen64Plus-Next (RetroArch's N64 core): the official x86 build with its default settings, and
  builds of commit 8623e49 for x86 and arm64. All full runs gave the right SAME RUN CHECK.
- **Version 4 has not been run on a handheld yet.** By calculation the emulator needs 57 to 115 % of one processor core of an Anbernic RG35XX SP, with our faster core from
  the [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack), and 21 to 43 % of another one. So WORLD and SPLIT are probably below full speed there.
- Version 3 scored 994 on that handheld with our faster core, 99 to 100 % speed in every scene.
- Nobody has listened to the sound yet.
- Other emulators may show different lighting or have no clock.
- On some computers a small black corner shows in the sky. The ARM build of the emulator draws the same moment correctly, so the game isn't the cause.

## Versions

- **4:** heavier again, see above.
- **3:** about twice as heavy. Old saved scores are ignored.
- **2:** the picture is announced as not interlaced, which it always was. Version 1 announced it wrongly. The scenes are the same.
- **1:** first version.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-mips-linux-gnu` (12.4.0), `binutils-mips-linux-gnu` and `python3`.
This gives exactly the file above. `bash source/build.sh test.z64 -DPART=2` repeats one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed. The program, start code, pictures, models, sounds and letters were all made for this game. No libraries are used.
The compiler adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no conditions for the
result). The text "RSP Gfx ucode F3DEX fifo 2.08" is in the program because emulators recognise the kind of drawing commands by
it. Only the text is there, no code.
