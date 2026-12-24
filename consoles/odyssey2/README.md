# Odyssey 2 Benchmark, version 1

**[Download Odyssey 2 Benchmark.bin](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/consoles/odyssey2/Odyssey%202%20Benchmark.bin)** (12 KB, for the Magnavox Odyssey 2 / Philips Videopac)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**The emulator needs `o2rom.bin`, a copyrighted start program of the console, in the system folder. It is not in this download.** We ran the game only with a small
start program of our own (`source/mkstart.py`). **It is untested with the original.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 20 | ships and saucers over moving lines |
| RACE | 20 | cars that come towards you |
| CROWD | 20 | figures that run and jump on floors |
| BATTLE | 20 | a maze from above with robots; the white marks are the looks ahead |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

Letters and some figures are the ones built into the picture chip.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS:** the slowest second of each scene in the console's own time, **not the speed of the emulator**. They should be 20 everywhere.
- **Check number:** made from everything that moves. **Version 1 has to show `D48C93F5`**, and "right". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: O2EM 1.18, with our own start program.

It has not been run on a handheld or on a real console yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh "Odyssey 2 Benchmark.bin"` on Ubuntu 24.04 with python3 and Python's own library. This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The other pictures, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the makers of the Odyssey 2.

No library is linked in. The compiler and assembler in `source` were made for these games too.
