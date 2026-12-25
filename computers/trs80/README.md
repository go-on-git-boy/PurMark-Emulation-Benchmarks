# TRS-80 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TRS-80 Benchmark.cmd](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/trs80/TRS-80%20Benchmark.cmd)** (18 KB, a program for a TRS-80 Model I or III with 48 KB)

**The emulator needs the computer's own system file (`rom-a.z1` and others for the Model I, `8041364.u104` and others for the Model III), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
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

Sound: one voice, through the cassette port. Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- A Model I needs its expansion box, because the clock is in there. Without it the game stands still.
- For a Model III, start `trs80m3` instead of `trs80l2`. It should also run on a Model 4 in its Model III mode, untested.
- From a real disk system it is untested. Copy it to a disk under a short name such as BENCH and type that name.
- Full speed is 41.7 seconds here, a score of about 1007.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.5, 2.5, 2.5 and 1.4. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `D6BC6DF8`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame trs80l2 -quik "TRS-80 Benchmark.cmd"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.7 seconds from the first scene to the result page, full speed is 42, with at most 50 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "TRS-80 Benchmark.cmd"` on Ubuntu 24.04 with the packages sdcc 4.2.0 and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Tandy.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
