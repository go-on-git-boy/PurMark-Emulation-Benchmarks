# P2000T Benchmark, version 1

**[Download Philips P2000T Benchmark.cas](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/p2000t/Philips%20P2000T%20Benchmark.cas)** (22 KB, for a Philips P2000T with 32 KB)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the computer comes before that.

No system file is needed, the emulator brings its own.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's
own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 5.0 | hills and three ships made of lines, clouds, explosions, sun |
| RACE | 3.8 | a bending road drawn line by line, cars and trees in many sizes, hills |
| CROWD | 3.8 | 24 figures that run and jump on moving floors, hills that move at another speed |
| BATTLE | 2.7 | a maze, one ray for each strip of the picture, robots, shots |

Sound: clicks from the beeper. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

- The tape starts by itself.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 5, 3, 3, 2.|
| CHECK | A number made from everything that moves and from the picture. **The right number is `D92AB303`, but version 1 of the game expects `6500893C`**, so it calls the right number wrong. `6500893C` is what the emulator M2000 0.9.3 shows, because of a fault in its processor (the overflow flag after subtracting and comparing). The speed isn't affected. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run was made in RetroArch's official x86 core on a computer: M2000 0.9.3. It showed `6500893C`, see CHECK above.

It has not been run on a handheld or on a real computer yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh "Philips P2000T Benchmark.cas"` on Ubuntu 24.04 with the packages sdcc 4.2.0, python3, python3-pil 10.2.0. This gives exactly the file above. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, maze and tune were all made for this game. The text pages use the letters built into the computer. No logo or program of the computer's maker is in it,
and the game isn't made or approved by Philips.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
