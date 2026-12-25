# PocketStation Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PocketStation Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/pocketstation/PocketStation%20Benchmark.zip)** (13 KB, for the PocketStation, the PlayStation's memory card with a display)

1. Unpack it and copy `PocketStation Benchmark.mcr` to your PocketStation games. It is a memory card with only this game on it.
2. The emulators ask for the console's BIOS under the name `pocketstation.bin` in their system folder. **Our `pocketstation.bin` can take its place for this game.** It is a small
   start program of our own, without any part of the maker's. It can't replace the real one for other games.

**If you already have a `pocketstation.bin` there, keep a copy of it first.** The game is untested with the console's own BIOS.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- All scenes make 32 pictures a second, before 16.
- Trees, cars and saucers are seen twice as far away, in more sizes.
- FLIGHT: 16 trees (before: 8), 4 saucers (2). RACE: 5 cars (2), 16 trees (8). CROWD: 10 figures (5). BATTLE: 4 robots (2), rays reach half as far again.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land with stripes that come nearer, two rows of hills, clouds, 16 trees, a ship and 4 saucers |
| RACE | a road that bends, 5 cars and 16 trees, sorted by distance |
| CROWD | 10 figures that run, jump and push each other |
| BATTLE | a maze, one ray for each column, walls in two shades, 4 robots |

The display has only 32 by 32 points, black or light. All scenes show 32 pictures a second. Each scene lasts 10.5 seconds at full speed.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **The four numbers above:** the fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should all be 32.
- **The long number:** made from everything that moves and from every ray of the maze. **Version 2 has to show `11A880AC`**, and RIGHT below it. Another number means that
  the emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, with at most 34 % of one processor core, in the core Pokket, with our own start file.

A full run in RetroArch's official x86 cores of Pokket and PokketStation on a computer gave the right number, with our start program. It has not been run on a real
console.

Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "PocketStation Benchmark.mcr"` on Ubuntu 24.04 with python3 and gcc-arm-none-eabi (13.2). This gives exactly the two files in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by Sony.

No library is linked in.
