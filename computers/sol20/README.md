# Sol-20 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Sol-20 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/sol20/Sol-20%20Benchmark.bin)** (9 KB, a program for a Processor Technology Sol-20 with 16 KB)

**The emulator needs the computer's own system file (solos.bin, 6574.bin and 6575.bin), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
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

Sound: a short note after every picture, over the loudspeaker of the Sol's music board. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **The start line needs a small script of ours:** [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/sol20/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. It puts the game into the memory and starts it.
- There is no tape. The file belongs at address 0100 (hex) and starts there. On the real computer `EX 0100` starts it.
- The picture is made of 64 by 42 blocks from ordinary letters and signs. It is the smaller game that we also made for the ZX81. We drew our own letters for the test, so with the real file it may look a little different.
- Each scene begins with an empty picture for half a second.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.1, 2.1, 2.5 and 2.2. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `55E2B0FE`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number. Start it with:

```sh
mame sol20 -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too fast:** 40.5 seconds from the first scene to the result page, full speed is 42, with 73 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`Z88DK=FOLDER bash source/build.sh "Sol-20 Benchmark.bin"` with python3 and z88dk 2.4. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Processor Technology.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
