# Dreamcast Benchmark, version 1

**[Download Dreamcast Benchmark.zip](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/dreamcast/Dreamcast%20Benchmark.zip)** (unpacked 2 MB, NTSC, 640x480)

Unpack it, copy the folder `Dreamcast Benchmark` to your Dreamcast games and open `Dreamcast Benchmark.gdi`. The three track files
have to stay next to it. No BIOS is needed in Flycast.

It starts by itself, needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page
to the results. Before the title page the screen is dark for a moment while the pictures are calculated.

![The four scenes and the result screen](pictures.png)

*The numbers in this picture are from a busy computer, not from a handheld.*

## The scenes

Each scene is always 600 steps of the game with one picture each, made for 60 pictures a second, whatever the speed. After them
the scene stands still for half a second.

| Scene | What it loads |
|---|---|
| STAGE | a textured 3D stage: ground, 14 columns, 5 turning rocks, sky, lit by the main processor |
| FIGHT | the stage and 2 large fighters, whose pictures are unpacked and sent to texture memory for every step of a move, sparks that push each other, bars |
| TEAM | the same with 4 fighters |
| SUPER | 4 fighters with shadows of their moves, more sparks, and large see-through beams and glows over the whole screen |

All scenes have music and hit sounds on the sound chip's own voices.

## The result screen

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game asks the memory card (VMU) for its clock, which emulators take from the device. So it stays right when the emulator is slow. |
| LOWEST | The fewest pictures in one real second. |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 60.0 (or 59.9 with rounding), unless the emulated console itself is too slow for the scene. |
| SCORE | 1000 x the geometric mean of REAL FPS / 60 over the four scenes. 1000 is full speed. Clearly more is only possible without the emulator's speed limit. |
| LAST TIME, BEST SCORE | Kept on the memory card as a normal save file of 2 blocks ("DC BENCHMARK"), and also shown on the title page of the next run. Nothing else on the card is changed. |
| SAME RUN CHECK | A number made from all fighters, sparks and bars at the end of every scene. **Version 1 has to show `50F69E96`.** Another number means that the emulator calculated something differently. |
| NO CLOCK | There is no memory card in any controller. Then only GAME FPS is known and nothing is kept, so time the run with a watch. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show pictures that the emulator leaves out (frame skip), or how much speed is to spare while the speed limit is on.

## Where it runs

- Run so far only on computers, in Flycast: RetroArch's official x86 core of 2026-12-23 with its default settings, and builds of
  commit 6c97987 for x86 and, with changes for the H700 chip, arm64. Every run that reached the end gave the right SAME RUN CHECK.
- One of 15 runs on x86 ended with a crash of the emulator in the middle. It did not happen again, and the cause is not known.
- It has not been run on a handheld yet.
- A real console would only start it from a device that reads .gdi images. That has not been tried.

## Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-sh4-linux-gnu` (13.3.0), `binutils-sh4-linux-gnu` and `python3`.
This makes the folder `Dreamcast Benchmark` with exactly the game files of the download.
`bash source/build.sh "../Scene 2" -DPART=2` repeats one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../LICENSE): free for any noncommercial use, not for sale. [Bundling](../BUNDLING.md) with consoles and games is allowed. The program, start code, disc image, pictures, fighters, sounds and letters were all made for this game. No
libraries are used. The compiler adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no
conditions for the result). The disc header carries the two short identification texts that the console asks for. It has no logo
and no code of the console's maker.
