# TRS-80 Model 100 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TRS-80 Model 100 Benchmark.co](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/m100/TRS-80%20Model%20100%20Benchmark.co)** (9 KB, a program for a TRS-80 Model 100 with 32 KB)

**The emulator needs the computer's own system file (m100rom.m12), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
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

Sound: a short note after every picture. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **Loading the file is untested.** For our runs the program was put straight into the memory and started there. With the real system file, put it into the computer as `BENCH.CO`, then type in BASIC `CLEAR 256,49152` and `RUNM "BENCH.CO"`.
- **Save what you need first.** The game uses the memory from 49152 to 62463 and doesn't return to the menu. Switch the computer off and on afterwards.
- The picture is made of 64 by 56 blocks in the middle of the display. A real display is slow, so moving things leave a trail there. MAME shows none.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.1, 2.0, 2.4 and 2.4. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `2A0D8405`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. It showed the same number in MAME 0.289. Start the computer with:

```sh
mame trsm100 -ramsize 32K
```

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`Z88DK=FOLDER bash source/build.sh "TRS-80 Model 100 Benchmark.co"` with python3 and z88dk 2.4. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Tandy or Kyocera.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
