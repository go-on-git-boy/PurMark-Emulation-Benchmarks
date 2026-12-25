# P/ECE Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download P-ECE Benchmark.pfi](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/p-ece/P-ECE%20Benchmark.pfi)** (512 KB, for emulators of Aquaplus' P/ECE)

**Only for emulators: don't write this file into a real P/ECE.** It is a picture of the console's whole memory, so it would replace the console's system, and the game doesn't
switch a real display on.

No system file is needed, because the game starts instead of the console's system.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- Trees, cars and saucers are seen twice as far away.
- FLIGHT: 32 trees (before: 16), 8 saucers (4). RACE: 8 cars (4), 32 trees (16). CROWD: 64 figures (32). BATTLE: 4 robots (2), rays reach half as far again.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | fields in perspective, worked out point by point, hills, clouds, 32 trees in 8 sizes, 8 saucers, shots |
| RACE | a road that bends through grass, 32 trees and 8 cars, sorted by distance |
| CROWD | 64 figures that run, jump and push each other on a moving floor, turning crystals |
| BATTLE | a maze, one ray for each of 64 strips, stone walls with pictures on them in every height, 4 robots, shots |

Each scene lasts 10.5 seconds at full speed. The display has only four greys. More shades are mixed with patterns of points.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SLOWEST SECOND:** the fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should be 30 everywhere.
- **CHECK:** made from everything that moves and from every ray of the maze. **Version 2 has to show `54BA6B7B`**, and "as it should be". Another number means that the
  emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of piece-emu 0.3 on a computer gave the right number.

The emulator may keep a save file (`.srm`) beside the game. The game never writes to it.

By our calculation the emulator needs 118 % of one processor core of an Anbernic RG35XX SP, so it is too slow for full speed there. Our
[faster piece-emu core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/p-ece-piece-emu) needs at most 32 % by calculation, and took up to 24 % when we measured it there.

It ran on one handheld, an Anbernic RG35XX SP with our own system, in our [faster core](https://github.com/go-on-git-boy/h700-core-pack): 42.3 seconds instead of 42.0, with at most 24 % of one processor core, and the right check number. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "P-ECE Benchmark.pfi"` on Ubuntu 24.04 with python3, numpy and Pillow 13.0.0. This gives exactly the file above. Another version of Pillow can
draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for our games. The game isn't made or approved by Aquaplus.

No library is linked in.
