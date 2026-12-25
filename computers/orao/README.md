# Orao Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Orao Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/orao/Orao%20Benchmark.bin)** (10 KB, a program for a PEL Orao 102 or 103)

**The emulator needs the computer's own system file (bas13.ic5 and crt13.ic6), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is **42.5 seconds**, counted in the emulated pictures of MAME 0.289.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, three clouds |
| RACE | a bending road drawn line by line, hills, four cars and your own |
| CROWD | 12 figures that run, jump and push on two floors |
| BATTLE | a maze, a ray for each of 32 columns, five robots |

Sound: a short note after every picture. Each scene always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **The start line needs a small script of ours:** [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/orao/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. It puts the game into the memory and starts it.
- There is no tape. The file belongs at address 0400 (hex) and starts there.
- The picture is made of 64 by 56 blocks. It is the smaller game that we also made for the ZX81.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | The game was planned for 42 seconds, but the emulated computer needs 42.5. **So divide 42500 by your measured seconds instead**: 1000 is full speed. |
| FPS, LOWEST | **Fixed numbers, not measured in your run.** The computer has no clock, so we measured each scene once in MAME: 2.7, 2.4, 2.8 and 2.9 pictures a second. Only your watch shows the speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `E7C260F8`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame orao103 -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 44.8 seconds from the first scene to the result page, full speed is 42.5. That is 95 % speed, with 35 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Orao Benchmark.bin"` on Ubuntu 24.04 with the packages cc65, python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by PEL.

Parts by others that are linked into it:

- helper routines of the [cc65](https://cc65.github.io/) compiler, under the [zlib license](cc65-LICENSE.txt)
