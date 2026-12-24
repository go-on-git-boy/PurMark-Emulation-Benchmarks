# Atari ST Benchmark, version 1

**[Download Atari ST Benchmark.st](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/atarist/Atari%20ST%20Benchmark.st)** (720 KB, for an Atari ST with a colour screen, 50 pictures a second)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the computer comes before that.

No system file is needed in **hatariB**: it has the free system EmuTOS built in, and the game ran with that. The older core named Hatari wants a
copyrighted `tos.img`. The game is untested there.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's
own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 2.9 | hills of filled, shaded areas, three ships, clouds, explosions, sun |
| RACE | 5.0 | a bending road drawn line by line, cars and trees in many sizes, hills |
| CROWD | 4.1 | 24 figures that run and jump on moving floors, hills that move at another speed |
| BATTLE | 5.0 | a maze, one ray for each strip of the picture, robots, shots |

Sound: three voices of the sound chip. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

- The program lies in the disk's AUTO folder and starts by itself.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 2, 5, 4, 5.|
| CHECK | A number made from everything that moves and from the picture. **Version 1 has to show `39E53CBA`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: hatariB 1.1 (commit 793b4e0).

It has not been run on a handheld or on a real computer yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh "Atari ST Benchmark.st"` on Ubuntu 24.04 with the packages gcc-m68k-linux-gnu 13.2, python3, python3-pil 10.2.0. This gives exactly the file above. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by Atari.

No library is linked in.
