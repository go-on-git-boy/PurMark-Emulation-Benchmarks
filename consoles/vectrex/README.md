# Vectrex Benchmark, version 1

**[Download Vectrex Benchmark.vec](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/consoles/vectrex/Vectrex%20Benchmark.vec)** (16 KB, for the Vectrex)

**It says "© GCE 1983" at the start, but GCE didn't make it.** The console starts only cartridges that contain this line. It is the only text of
the maker in the file, and it isn't true for this game: that was made in 2026 and has the license below.

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
The console's own title comes before that, for about 13 seconds.

No system file is needed: the emulator has the console's start program built in.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 33 | a ground of lines, saucers, ships, explosions |
| RACE | 33 | a road that bends, cars and trees |
| CROWD | 33 | figures that run, jump and push each other on several floors |
| BATTLE | 4.7 | a maze, one ray for each strip of the picture, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

The letters look thin and flicker a little in some emulators.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS:** fixed numbers. They are left out if a picture was late.
- **Check number:** made from everything that moves. **Version 1 has to show `E43D0EF8`**, and "as it should be". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: VecX 1.2.

It has not been run on a handheld or on a real console yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh "Vectrex Benchmark.vec"` on Ubuntu 24.04 with python3 and Python's own library. This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the owners of the Vectrex.

No library is linked in. The compiler and assembler in `source` were made for these games too.
