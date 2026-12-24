# Game.com Benchmark, version 1

**[Download Game.com Benchmark.zip](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/handhelds/game-com/Game.com%20Benchmark.zip)** (89 KB, for Tiger's Game.com)

1. Unpack it and copy `Game.com Benchmark.tgc` to your Game.com games.
2. The emulator asks for the console's own program under the name `gamecom.zip` in its system folder. **If you have no real one, put our `gamecom.zip` there**, without unpacking
   it. It is a small start program of our own, without any part of the maker's, and it starts only this game.

**If you already have a `gamecom.zip` there, keep it and don't replace it.** The game should then be found in the console's own menu, but that is untested.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | fields that come nearer in 43 strips, hills, clouds, 16 trees in 8 sizes, saucers, shots |
| RACE | a road that bends, in 43 strips, 16 trees and 4 cars |
| CROWD | 24 figures that run, jump and push each other on a moving floor, turning crystals |
| BATTLE | a maze, one ray for each of 50 columns, stone walls, robots, shots |

Each scene lasts 10.5 seconds at full speed.

The emulator lets the console's drawing chip work much faster than a real one, so a real console would be slower.

A small square with a cross on the picture is the emulator's own touch pointer.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SLOWEST SECOND:** the fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should be 30, 30, 30 and 25.
- **CHECK:** made from everything that moves and from every ray of the maze. **Version 1 has to show `4D6B3324`**, and "as it should be". Another number means that the
  emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of Cub Spiele.Com 0.1.1 on a computer gave the right number, with our start program. It has not been run on a real console.

We estimate that it needs a little more than half of one processor core of an Anbernic RG35XX SP. That is not a measurement.

It has not been run on a handheld yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh "Game.com Benchmark.tgc"` on Ubuntu 24.04 with python3, numpy and Pillow 13.0.0. This gives exactly the two files in the download. Another version of Pillow can
draw the pictures a little differently.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for our games. The start of the cartridge file holds the nine letters by which the console
knows a cartridge. The game isn't made or approved by Tiger or Hasbro.

No library is linked in.
