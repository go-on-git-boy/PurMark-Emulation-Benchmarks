# Pokemon mini Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Pokemon mini Benchmark.min](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/pokemon-mini/Pokemon%20mini%20Benchmark.min)** (64 KB, for the Pokémon mini)

It plays by itself, needs no button and no BIOS file, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- Trees, cars and saucers are seen twice as far away, in more sizes.
- FLIGHT: 16 trees (before: 8), 6 saucers (4). RACE: 8 cars (4), 16 trees (8). CROWD: 18 figures (12). BATTLE: 4 robots (2), rays reach half as far again.
- The hills have a second row and trees. The console can show 24 small things, more isn't possible.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 12 | land with stripes that come nearer, two rows of hills, clouds, 16 trees, a ship and 6 saucers |
| RACE | 9 | a road that bends, 8 cars and 16 trees, sorted by distance |
| CROWD | 12 | 18 figures that run, jump and push each other |
| BATTLE | 6 | a maze, one ray for each column, walls in two shades, 4 robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

The display has only 96 by 64 points, black or light. Grey things in the picture come from quick changes between the two.

In BATTLE a robot can stand in front of the scene's name for a moment. It has no effect on the result.

## The result page

| Name | Meaning |
|---|---|
| (your watch) | 42.2 seconds are 100 %. The result page doesn't show this. **Speed in per cent = 4220 / your measured seconds.** |
| FPS | The fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should be 12, 09, 12 and 06. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `0ADBA254`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: PokeMini, with the free BIOS built into the emulator.
**With the console's own BIOS file it is untested**, and that may refuse the game, because the word it looks for in a cartridge is left out.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.3 seconds from the first scene to the result page instead of 42, with at most 22 % of one processor core, in the core PokeMini. It has not been run on a real console. Nobody has listened to its sound yet, only the loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Pokemon mini Benchmark.min"` on any computer with `python3`, nothing else is needed. This gives exactly the file above.
A second value after the file's name sets the expected check number, a third (0 to 3) repeats one scene without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Nintendo or The Pokémon Company.

No library and nobody else's code is in the game.
