# DOS Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download DOSBENCH.COM](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/dos/DOSBENCH.COM)** (40 KB, for a PC with a 386, VGA and a sound card with FM voices)

It is an ordinary, unpacked DOS program. Browsers often warn about files that end in `.COM`.

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the computer comes before that.

No system file is needed, the emulator brings its own.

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
| FLIGHT | 11.1 | hills of filled, shaded areas (9 by 13 corners), six ships, clouds, explosions, sun |
| RACE | 16.6 | a bending road drawn line by line, 6 cars and 6 trees in many sizes, hills |
| CROWD | 11.1 | 72 figures that run and jump on moving floors, hills that move at another speed |
| BATTLE | 10.0 | a maze, one ray for each strip of the picture, 16 robots, up to 10 shots |

Sound: three FM voices. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

- The speed of the emulated PC is the emulator's default. With another setting of its cycles the FPS and what is loaded stay the same or fall, and the check number stays.
- DOS allows only 8 letters, so the file is called DOSBENCH.COM.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 11, 16, 11, 10. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `E9DEFE70`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: DOSBox-pure 1.0-preview8.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 49.9 seconds from the first scene to the result page, full speed is 42. That is 84 % speed, with at most 29 % of one processor core, in the core DOSBox Pure.

It has not been run on a real computer yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "DOSBENCH.COM"` on Ubuntu 24.04 on a PC with the packages gcc 13.2 (binutils 2.42), python3, python3-pil 10.2.0. This gives exactly the file above. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by the makers of DOS or the PC.

No library is linked in.
