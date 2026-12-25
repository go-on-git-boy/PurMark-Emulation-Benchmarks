# Thomson MO5 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Thomson MO5 Benchmark.m5](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/thomson/Thomson%20MO5%20Benchmark.m5)** (64 KB, for a Thomson MO5 with a 64 KB cartridge)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the computer comes before that.

**No system file is needed:** the emulator brings its own. **Keep `MO5` or the ending `.m5` in the file name.** The emulator chooses the computer by it, and the TO models can't run
the game.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's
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
| FLIGHT | 2.6 | hills made of lines (8 by 11 corners), six ships, clouds, explosions, sun |
| RACE | 2.6 | a bending road drawn line by line, 6 cars and 6 trees in many sizes, hills |
| CROWD | 2.9 | 48 figures that run and jump on moving floors, hills that move at another speed |
| BATTLE | 2.0 | a maze, one ray for each strip of the picture, 16 robots, up to 10 shots |

Sound: clicks from the built-in buzzer. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

- The cartridge has four banks of 16 KB that change when the addresses BFFC to BFFF are read, as Theodore does it. Whether every other emulator has that is untested.
- `bash source/reference.sh` calculates the check number on a PC with another compiler and other drawing: it is the same.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 2, 2, 2, 2. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `28C2A2BF`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Theodore v3.2 (commit 83d1fab).

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.3 seconds from the first scene to the result page, full speed is 42, with at most 14 % of one processor core, in the core Theodore.

It has not been run on a real computer yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Thomson MO5 Benchmark.m5"` on Ubuntu 24.04 with gcc, python3, Pillow 10.2.0, pycparser and [6809tools](https://github.com/8bitworkshop/6809tools) (commit 1ff9f4c, CMOC 0.1.67 and
lwtools). Two builds on the computer where it was made gave the same file. We haven't built it on a second one. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by Thomson.

No library is linked in.
