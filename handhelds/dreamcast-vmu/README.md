# Dreamcast VMU Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download VMU Benchmark.vms](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/dreamcast-vmu/VMU%20Benchmark.vms)** (17 KB, for the VMU, the Dreamcast's memory card with a display)

It plays by itself, needs no button and no BIOS file, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it takes 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- Trees, cars and saucers are seen twice as far away, in more sizes.
- FLIGHT: 16 trees (before: 8), 4 saucers (3). RACE: 6 cars (3), 16 trees (8). CROWD: 9 figures (6). BATTLE: 4 robots (2), rays reach half as far again.
- The game's memory (240 bytes) is full, so more isn't possible.
- The four robots cost time: BATTLE makes 3 pictures a second, before 4.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 7 | land with stripes that come nearer, two rows of hills, clouds, 16 trees, a ship and 4 saucers |
| RACE | 6 | a road that bends, 6 cars and 16 trees, sorted by distance |
| CROWD | 7 | 9 figures that run, jump and push each other |
| BATTLE | 3 | a maze, one ray for each column, walls in two shades, 4 robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

The display has only 48 by 32 points, black or light.

## The result page

| Name | Meaning |
|---|---|
| (your watch) | 42.0 seconds are 100 %. The display is too small to show this. **Speed in per cent = 4200 / your measured seconds.** |
| FPS | The fewest pictures a second in the console's own time, **not the speed of the emulator**. They should be 07 and 06 (FLIGHT, RACE), below them 07 and 03 (CROWD, BATTLE). Less means that the emulated console itself couldn't keep up. |
| CHK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `8A415911`**, and RIGHT below it. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right check number: VeMUlator, without a BIOS file.

- **No dot in the folder names:** the emulator doesn't start the game when a folder on the way to the file has a dot in its name.
- **It can crash when you close the game.** VeMUlator does that in RetroArch with every game file, an empty one too. The result page is shown before that, so nothing is lost.
- **It is loud:** the emulator plays the VMU's beeper at full loudness, so turn the volume down first.
- **A real VMU would be slower.** The game is made for the speed of the emulator, which does one command in every step of the clock.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 45.9 seconds from the first scene to the result page, full speed is 42. That is 92 % speed, with at most 7 % of one processor core, in the core VeMUlator. Loading a saved state and "Restart" don't work there.

It has not been run on a real console yet. Nobody has listened to its sound yet, only the loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "VMU Benchmark.vms"` on any computer with `python3`, nothing else is needed. This gives exactly the file above.
A second value after the file's name sets the expected check number, a third (0 to 3) repeats one scene without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Sega.

No library and nobody else's code is in the game.
