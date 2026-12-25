# Palm Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Palm Benchmark.prc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/palm/Palm%20Benchmark.prc)** (24 KB, for a Palm organizer with Palm OS 2 to 4 and 160 by 160 points, two shades)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the organizer comes before that.

**The emulator needs a copyrighted system file that is not in this download: `palmos41-en-m515.rom`.** We ran the game only with a small start file of our own
(in `source/testrom`; it is no Palm OS). **It is untested with the real file**, also whether the real system accepts the program.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated organizer's
own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run draws about twice as much as in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The load on the emulator stays about the same: the emulated processor was already busy all the time, so the new things are paid for with faster
drawing.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 14.2 | hills of filled, shaded areas (9 by 13 corners), six ships, clouds, explosions, sun |
| RACE | 33.3 | a bending road drawn line by line, 6 cars and 6 trees in many sizes, hills |
| CROWD | 25.0 | 72 figures that run and jump on moving floors, hills that move at another speed |
| BATTLE | 33.3 | a maze, one ray for each strip of the picture, 16 robots, up to 10 shots |

Sound: one voice of the organizer's beeper. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original organizer can draw. They don't mean that the emulator is slow.**

- **Second start:** the emulator writes the organizer's memory (16 MB, ending in .ram) next to the game when it is closed. With the real system the next start should then show the organizer's list of programs, and the game has to be chosen there. Without that .ram file the game starts by itself again. The same file keeps an old version of the game alive: delete it when the game is replaced.
- A slower Palm (16 or 20 MHz) may show lower FPS.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the organizer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 14, 33, 25, 33. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `D893A3BE`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Mu 1.3.3 (commit afaeb15), with our own start file.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.3 seconds from the first scene to the result page, full speed is 42, with at most 20 % of one processor core, in the core Mu, with our own start file.

It has not been run on a real organizer yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Palm Benchmark.prc"` on Ubuntu 24.04 with the packages gcc-m68k-linux-gnu 13.2, python3, python3-pil 10.2.0. This gives exactly the file above. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the organizer's maker is in it,
and the game isn't made or approved by Palm.

No library is linked in.
