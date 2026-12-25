# Timex Sinclair 2068 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Timex Sinclair 2068 Benchmark.dck](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/ts2068/Timex%20Sinclair%202068%20Benchmark.dck)** (24 KB, a cartridge for a Timex Sinclair 2068)

**The emulator needs the computer's own system file (ts2068_h.rom and ts2068_x.rom), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, five clouds |
| RACE | a bending road, hills, three cars and three trees in four sizes |
| CROWD | 24 figures that run, jump and push on three floors |
| BATTLE | a maze, a ray for each strip of the picture, eight robots and their shots |

Sound: three voices and noise of the sound chip. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- The screen is in a mode that a ZX Spectrum doesn't have: two colours for every eight points of every line.
- The start of the cartridge follows the published description. The computer's own start program hasn't started it yet.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.7, 3.1, 3.1 and 2.8. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `3DDF5AC6`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. It showed the same number in MAME 0.289. Start it with:

```sh
mame ts2068 -cart "Timex Sinclair 2068 Benchmark.dck"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 53.2 seconds from the first scene to the result page, full speed is 42. That is 79 % speed, with at most 99 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Timex Sinclair 2068 Benchmark.dck"` on Ubuntu 24.04 with the packages sdcc 4.2.0 and python3. This gives exactly the file above. Another version of the tools can give a slightly different file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Timex or Sinclair.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
