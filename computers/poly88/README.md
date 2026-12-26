# Poly-88 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Poly-88 Benchmark.img](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/poly88/Poly-88%20Benchmark.img)** (10 KB, a program for a PolyMorphic Poly-88 with its picture card and 16 KB of memory from address 2000 (hex) on)

**The emulator needs the computer's own system file (polymon4.bin, 6571.bin and others), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, three clouds |
| RACE | a bending road drawn line by line, hills, four cars and your own |
| CROWD | 12 figures that run, jump and push on two floors |
| BATTLE | a maze, a ray for each of 32 columns, five robots |

The computer has no loudspeaker, so the game is silent. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **The 42 seconds hold for MAME 0.264. In MAME 0.289 a run at full speed takes only 39.4 seconds,** and the numbers for the pictures are up to 0.2 lower. The game counts empty letters on the serial line to know the time, and the two versions send them at different speeds. For MAME 0.289 divide 39400 by your seconds. The check number is the same in both.
- On a real computer the run should be about a tenth faster than 42 seconds, untested.
- The picture is made of 64 by 42 blocks. It is the smaller game that we also made for the ZX81.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.0, 1.9, 2.3 and 2.2. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `49C96865`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number. Start it with:

```sh
mame poly88 -dump "Poly-88 Benchmark.img"
```

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 43.0 seconds from the first scene to the result page, full speed is 39.4. That is 92 % speed, in a repaired MAME 0.289. Nobody has listened to it there.

It has not been run in another emulator, or on a real computer.

<details>
<summary><b>Build</b></summary>

`Z88DK=FOLDER bash source/build.sh "Poly-88 Benchmark.img"` with python3 and z88dk 2.4. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by PolyMorphic Systems.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
