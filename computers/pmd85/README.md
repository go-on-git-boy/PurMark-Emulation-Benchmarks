# PMD 85 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PMD 85 Benchmark.ptp](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pmd85/PMD%2085%20Benchmark.ptp)** (9 KB, for a PMD 85-1 or a later one, a tape for the memory from 0100)

**MAME needs the computer's own system files (`pmd85-1.bin` and `pmd85-1.bas`), which are copyrighted and not in this download.** We ran the game only with small start files of our own (`source/testrom/mkstart.py`). **It is untested with the real files, and so is loading it from the tape:** in our test the program was put straight into the memory.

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

Sound: a short note after every picture, from the loudspeaker. The picture is green with two levels of brightness and made of 64 by 56 blocks, so this is a smaller game than those for most other home computers.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | **Always the same: 2.3, 1.8, 2.5 and 2.9.** This computer has no clock that a program could read, so we measured the times once in MAME and built them in. Only a watch shows the speed. |
| CHECK | A number made from everything that moves. **Version 1 has to show `E3CFEAF7`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on a computer gave the right number, with the program put into the memory. This is how it should start from the tape, untested:

```sh
mame pmd851 -cassette "PMD 85 Benchmark.ptp"
```

Type `MGLD 00`, let the tape run, and then type `JUMP 0100`.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.1 seconds from the first scene to the result page, full speed is 42, with 38 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer. With the colour extension ColorACE, the darker parts get another colour. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`Z88DK=FOLDER bash source/build.sh "PMD 85 Benchmark.ptp"` with python3 and z88dk 2.4. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by the makers of the PMD 85.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
