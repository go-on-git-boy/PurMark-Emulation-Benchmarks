# N64 Benchmark, version 5

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download N64 Benchmark.z64](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/n64/N64%20Benchmark.z64)** (3 MB, for the Nintendo 64, NTSC)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, figures, camera, colors, order and timing, at 60 pictures a second in every scene (version 4: 30).
A run takes **46 seconds** at full speed, from the title page to the results.

It plays by itself, needs no button and stays on its result page.

![The title page, the four scenes and the result page](pictures.png)

*The numbers in this picture are from a busy computer, not from a handheld.*

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below | a wide land with haze, loudspeakers that bend, two layers of mist, 90 clouds, sparks |
| RACE | every car is driven by a smaller car, on a tongue between teeth | a living road with two layers of pictures, stacks of cars, 45 pairs of teeth, shadows |
| CROWD | the microphone tells the jokes, its stand is the comedian | a hall full of cats, one by one, a brick wall, curtains, smoke, rays of light |
| BATTLE | the band plays at its own funeral, kittens hang on the strings | 4 musicians, 7 cats, walls of loudspeakers, calculated fire, 12 beams of light, fog, shadows |

There are no words in the scenes, only a bar that shows how far each one is. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- 320 x 240 points instead of 640 x 480, and smaller pictures on the things.
- Far cars, teeth, cats and people have fewer triangles.
- Shadows fall only on the ground and on the wall behind the comedian.
- Arms and hair of the band bend in a few steps.

</details>

## The result page

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game reads the clock that some N64 cartridges have. Emulators give it the device's own time, so it stays right when the emulator is slow. |
| LOWEST | The fewest pictures in one real second. |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 60.0, unless the emulated console itself is too slow. |
| SCORE | 1000 x the geometric mean of REAL FPS / 60 over the four scenes. **1000 is full speed.** |
| LAST TIME, BEST SCORE | Kept in the cartridge's save memory. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 5 has to show `A92DDF01`**. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 5 has new scenes, so its numbers can't be compared with those of older versions.

It can't show pictures that the emulator leaves out.

## Where it runs

- It needs an emulator that imitates the graphics and sound microcode (called HLE, the usual setting). With exact microcode (LLE) and on a real console there is no picture.
- Full runs on computers gave the right number and 60.0 GAME FPS in Mupen64Plus-Next: the official x86 build, and our faster arm64 build from the [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack).
- **It doesn't start in ParaLLEl N64**, which doesn't accept our own start program.
- By calculation the busiest part of that faster core needs 83 to 91 % of one processor core of an Anbernic RG35XX SP. How long the graphics chip takes isn't in this number.
- **Version 5 ran on an Anbernic RG35XX SP** on 2026-12-25 with our faster core, at about half speed: score 493 of 1000, 29.1 to 30.1 pictures a second, with the right check number. Version 3 ran on an Anbernic RG35XX SP with our faster core and scored 994 of 1000.
- Nobody has listened to it yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUT.z64` on Ubuntu 24.04 with `gcc`, `gcc-mips-linux-gnu` (12.4.0), `binutils-mips-linux-gnu`, `ffmpeg` and `python3`. This gives exactly the file above.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. To make it harder, change only `source/load.h`.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

The compiler adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no conditions for the result).
The text "RSP Gfx ucode F3DEX fifo 2.08" is in the program because emulators recognise the kind of drawing commands by it. Only the text is there, no code.
