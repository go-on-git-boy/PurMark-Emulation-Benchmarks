# Pokemon mini Benchmark, version 1

**[Download Pokemon mini Benchmark.min](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/handhelds/pokemon-mini/Pokemon%20mini%20Benchmark.min)** (64 KB, for the Pokémon mini)

It plays by itself, needs no button and no BIOS file, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 12 | land with stripes that come nearer, hills, clouds, trees, a ship and others |
| RACE | 9 | a road that bends, cars and trees, sorted by distance |
| CROWD | 12 | figures that run, jump and push each other |
| BATTLE | 6 | a maze, one ray for each column, walls in two shades, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

The display has only 96 by 64 points, black or light. Grey things in the picture come from quick changes between the two.

## The result page

| Name | Meaning |
|---|---|
| (your watch) | 42.2 seconds are 100 %. The result page doesn't show this. **Speed in per cent = 4220 / your measured seconds.** |
| FPS | The fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should be 12, 09, 12 and 06. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 1 has to show `5ECC131D`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: PokeMini, with the free BIOS built into the emulator.
**With the console's own BIOS file it is untested**, and that may refuse the game, because the word it looks for in a cartridge is left out.

It has not been run on a handheld or on a real console yet. Nobody has listened to its sound yet, only the loudness was measured.

## Build

`bash source/build.sh "Pokemon mini Benchmark.min"` on any computer with `python3`, nothing else is needed. This gives exactly the file above.
A second value after the file's name sets the expected check number, a third (0 to 3) repeats one scene without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Nintendo or The Pokémon Company.

No library and nobody else's code is in the game.
