# Challenger 1P Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Challenger 1P Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/osi/Challenger%201P%20Benchmark.bin)** (9 KB, a program for an Ohio Scientific Challenger 1P Series 2 or Superboard II with 20 KB)

**The emulator needs the computer's own system file (monde01.u13, chgsup2.u41 and others), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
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

Sound: a bass and a melody in turn. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **The start line needs a small script of ours:** [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/osi/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. It puts the game into the memory and starts it.
- There is no tape. The file belongs at address 0300 (hex) and starts there.
- The computer has no clock. The game counts the letters that go out on the serial line, 30 a second. The line has to be set to 300 bits a second, as it is from the factory.
- The picture is made of 64 by 56 blocks. It is the smaller game that we also made for the ZX81.
- The game also writes colours, but MAME shows this computer in white only, so nobody has seen them.
- A television shows only the middle part of the picture. MAME shows all of it.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.7, 2.5, 3.0 and 3.0. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `934CDC59`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame c1p -ramsize 20K -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 43.3 seconds from the first scene to the result page, full speed is 42, in MAME. Nobody has listened to it there.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Challenger 1P Benchmark.bin"` on Ubuntu 24.04 with the packages cc65, python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Ohio Scientific.

Parts by others that are linked into it:

- helper routines of the [cc65](https://cc65.github.io/) compiler, under the [zlib license](cc65-LICENSE.txt)
