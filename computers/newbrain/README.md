# NewBrain Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NewBrain Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/newbrain/NewBrain%20Benchmark.bin)** (7 KB, a program for a Grundy NewBrain with 32 KB)

**The emulator needs the computer's own system file (aben20.rom, cd20tci.rom and others), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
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

The computer has no sound. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **The start line needs a small script of ours:** [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/newbrain/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. It puts the game into the memory and starts it.
- **The 7 at the end of the start line has to stay.** The computer has its memory ready only after six seconds.
- There is no tape. The file belongs at address 0F00 (hex) and starts there.
- The picture is made of 80 by 46 blocks from ordinary letters and signs, because MAME 0.289 doesn't show the computer's fine graphics yet. It is the smaller game that we also made for the ZX81.
- MAME says itself that this computer isn't finished in it.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.5, 2.6, 2.0 and 2.0. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `558660C3`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame newbrain -exp "" -autoboot_script "start in MAME.lua" -autoboot_delay 7
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 45 to 48 seconds from the first scene to the result page, full speed is 42. That is about 90 % speed, with 99 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "NewBrain Benchmark.bin"` on Ubuntu 24.04 with the packages sdcc 4.2.0 and python3. This gives exactly the file above. Another version of the tools can give a slightly different file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Grundy.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
