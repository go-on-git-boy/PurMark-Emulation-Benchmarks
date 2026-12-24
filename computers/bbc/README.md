# BBC Micro Benchmark, version 1

**[Download BBC Micro Benchmark.ssd](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/bbc/BBC%20Micro%20Benchmark.ssd)** (a disc image of 200 KB)

For a BBC Micro Model B with 32 KB and a disc drive. SHIFT + BREAK starts it. Most emulators do that by themselves, otherwise type
`*RUN GAME`. Some emulators write to the disc image, so keep a copy.

It needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Loading takes about 3 seconds before that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The BBC Micro has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

| Scene | What it loads |
|---|---|
| FLIGHT | hills and three ships made of lines, 1 bit a point, two pictures in turn, the colour changes on every row of the screen by a timer interrupt |
| RACE | a road in 8 colours (4 bits a point) that moves by changing colours in the video chip, trees and cars in 6 sizes |
| CROWD | 42 figures made of teletext block signs that walk and bump into each other (the teletext chip) |
| BATTLE | a maze, one ray for each of 32 strips, 2 bits a point, robots and shots |

All scenes play a tune with bass and drum on the sound chip. The processor draws everything, because the BBC Micro has no sprites.
Once loaded, the game works with the hardware only and doesn't call the system's ROM.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| BBC FPS, lowest | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Version 1 shows 6.2, 10.0, 25.0 and 7.1, as planned for each scene. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `CD85D415`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run so far only on computers, in b2: RetroArch's official x86 core of 2026-12-24 with its default settings, and builds of commit
  13a9eb9 of zoltanvb/b2-libretro for arm64. All full runs gave the right SAME RUN CHECK, also with all 9 kinds of BBC Micro that
  the emulator offers (Model B with 5 disc interfaces, B+, B+128, Master 128).
- It has not been run on a handheld or on a real BBC Micro yet.
- It is made for the 6502 of the Model B at 2 MHz and a 50 Hz television. A second processor is not used.

## Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `cc65` (2.19), `python3` and `python3-pil`. This gives exactly the file
above. `bash source/build.sh test.ssd -DPART=2` repeats one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, maze, figures, tune, scene names and disc image were all made for this game. The text pages use the letters of the computer's own
teletext chip.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
