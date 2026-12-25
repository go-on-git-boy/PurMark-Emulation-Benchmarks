# Socrates Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Socrates Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/socrates/Socrates%20Benchmark.zip)** (21 KB, for the VTech Socrates (1988), a cartridge and our own start file)

Unpack the download, but not the zip in it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `socrates.zip`, which does nothing but start our game.

**Put it into MAME's rom folder only if you have no `socrates.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and missing speech files, and starts it all the same. The cartridge should start with the real file too, which is untested.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | A land of lines that is made up on the way, three ships that turn and hit each other, clouds |
| RACE | A road with bends, calculated line by line, five other cars and trees that grow as they come near |
| CROWD | 24 figures that walk, jump and turn back, two layers of ground |
| BATTLE | A maze seen from inside, robots and shots |
| Sound | Tune on one voice, bass and drum on the other |

The picture has 160 by 100 points in 16 colours. The processor draws everything itself. Sound: a tune, and bass and drum.

**The few pictures a second are what the original console can draw. They don't mean that the emulator is slow.** MAME slows the processor down by a rough estimate, so a real console may show other numbers.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.3, 2.5, 2.5 and 2.6. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `CDD47F6D`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame socrates -cart "Socrates Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 44.6 seconds from the first scene to the result page, full speed is 42. That is 94 % speed, with at most 41 % of one processor core, in MAME.

It has not been run on a real console. MAME is too heavy for slower handhelds. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with sdcc 4.2.0, python3 and Pillow. This gives exactly the two files in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by VTech.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
