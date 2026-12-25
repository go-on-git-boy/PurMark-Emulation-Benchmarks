# Memotech MTX Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Memotech MTX Benchmark.run](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/mtx/Memotech%20MTX%20Benchmark.run)** (17 KB, for a Memotech MTX512)

**The emulator needs the computer's own system file (`mtx1a.9h` and others), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | 16 saucers with all 32 figures of the picture chip, land that comes nearer, hills that go by |
| RACE | a bending road in 48 pairs of lines, 12 cars and 12 trees |
| CROWD | 30 figures that run, jump and push on six floors |
| BATTLE | a maze with a ray for each of 32 columns, 20 rows high, 12 robots |

Sound: two voices and noise of the sound chip. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- Parts of figures flicker where more than four meet on a line: the picture chip shows no more.
- The .run format is one of emulators. On a real computer the program has to be put to address 4000 (hex) and started there.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 25, 8.3, 50 and 10. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `ECE1640B`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame mtx512 -quik "Memotech MTX Benchmark.run"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.6 seconds from the first scene to the result page, full speed is 42, with at most 79 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Memotech MTX Benchmark.run"` on Ubuntu 24.04 with the packages sdcc 4.2.0 and python3. This gives exactly the file above. Another version of the tools can give a slightly different file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Memotech.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
