# Game and Watch Core Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game and Watch Benchmark.mgw](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/game-and-watch/Game%20and%20Watch%20Benchmark.mgw)** (492 KB, for the emulator gw-libretro, called Game & Watch in RetroArch)

No other file is needed. It is only for this one emulator.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**No watch is needed:** the game reads the real clock, in whole seconds.

![The title page, the four scenes and the result page](pictures.png)

*The time and speed in this picture are from a run without a speed limit. At full speed it shows 42 seconds and 100 %.*

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- Trees, cars and saucers are seen twice as far away, in one more size.
- FLIGHT: 44 trees (before: 22), 12 saucers (6), 120 flakes (60). RACE: 12 cars (6), 44 trees (22). CROWD: 68 figures (34), 16 crystals (8). BATTLE: 120 rays and strips of wall (60), 32 robots (16), up to 10 shown at once (6).

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | fields in 42 strips that move by themselves, hills, clouds that let light through, 44 trees, 12 saucers and shots, 120 flakes |
| RACE | a road that bends, in 42 strips, 44 trees and 12 cars, sorted by distance |
| CROWD | 68 figures that run, jump and push each other on a moving floor, 16 turning crystals |
| BATTLE | a maze, one ray for each of 120 columns, walls of stones, 32 robots, shots |

Real Game & Watch devices can't run other programs. This emulator doesn't imitate their chips: it plays small programs in the language Lua that put pictures on a
background. This game is such a program, and gives the emulator much more to do than the usual games.

Each scene has 630 steps, 60 a second.

## The result page

- **PICTURES MADE:** always 630 in every scene.
- **REAL TIME:** whole seconds for all four scenes, by the real clock. 42 is full speed.
- **SPEED:** 4200 divided by that time. One second more or less changes it by 2 or 3 %.
- **CHECK:** made from everything that moves. **Version 2 has to show `7DD9A47B`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of gw-libretro 1.6.3 on a computer gave the right number. It showed 42 seconds and 100 %.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, with at most 52 % of one processor core, in the core gw-libretro. Loading a saved state and "Restart" don't work there.

Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Game and Watch Benchmark.mgw"` on Ubuntu 24.04 with python3, numpy and Pillow 13.0.0. This gives exactly the file above. Another version of Pillow can
draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by Nintendo.

Nothing of the emulator or its games is in the file.
