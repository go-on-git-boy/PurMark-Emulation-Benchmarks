# SPC-1000 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download SPC-1000 Benchmark.tap](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/spc1000/SPC-1000%20Benchmark.tap)** (227 KB, a tape file for a Samsung SPC-1000)

**The emulator needs the computer's own system file (spcall.rom), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is **43.1 seconds**, counted in the emulated pictures of MAME 0.289.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, five clouds |
| RACE | a bending road, hills, three cars and three trees in four sizes |
| CROWD | 24 figures that run, jump and push on three floors |
| BATTLE | a maze, a ray for each strip of the picture, eight robots and their shots |

Sound: three voices and noise of the sound chip. Each scene always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **Loading it with the computer's own tape command is untested.** The form of the tape follows public descriptions. For our runs a small script of ours read the program out of the tape file, put it into the memory and started it: [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/spc1000/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder.
- The picture has 256 by 172 points in one colour. The colours at the edges come from the way a television shows fine points of this computer, as MAME draws it.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | The game was planned for 42 seconds, but the emulated computer needs 43.1. **So divide 43100 by your measured seconds instead**: 1000 is full speed. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 4.0, 3.3, 3.3 and 3.1. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `36703AD4`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and 0.289 on a computer gave the right number. Start it with:

```sh
mame spc1000 -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 45.2 seconds from the first scene to the result page, full speed is 43.1. That is 95 % speed, with 31 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "SPC-1000 Benchmark.tap"` on Ubuntu 24.04 with the packages sdcc 4.2.0 and python3. This gives exactly the file above. Another version of the tools can give a slightly different file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Samsung.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
