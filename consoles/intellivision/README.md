# Intellivision Benchmark, version 1

**[Download Intellivision Benchmark.int](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/consoles/intellivision/Intellivision%20Benchmark.int)** (24 KB, for the Intellivision)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**The emulator needs `exec.bin` and `grom.bin`, copyrighted start programs of the console, in the system folder. They are not in this download.** We ran the game only with small
start programs of our own (`source/mkstart.py`). **It is untested with the originals.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 20 | a ground of stripes that comes nearer, saucers and ships |
| RACE | 12 | a road that bends, bent line by line, cars, striped land |
| CROWD | 20 | figures that run and jump on floors, in front of rows of waving figures |
| BATTLE | 6 | a maze, one ray for each strip of the picture, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above (the lowest are rounded). Less means that the emulated console itself couldn't keep up.
- **Check number:** made from everything that moves. **Version 1 has to show `465FF55D`**, and "as it should be". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: FreeIntv 1.2, with our own start program.

It has not been run on a handheld or on a real console yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh "Intellivision Benchmark.int"` on Ubuntu 24.04 with python3 and Python's own library. This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the owners of the Intellivision.

No library is linked in. The compiler and assembler in `source` were made for these games too.
