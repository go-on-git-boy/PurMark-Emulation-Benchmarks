# NEC TK-80 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NEC TK-80 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/tk80/NEC%20TK-80%20Benchmark.bin)** (8 KB, a program for an NEC TK-80 with its picture unit TK-80BS and memory from 8000 to CFFF (hex))

**The emulator needs the computer's own system file (tk80.dummy, bsmon.l1, font.rom and two more), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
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

MAME has no sound for this computer, so the game is silent. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **The start line needs a small script of ours:** [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/tk80/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. It puts the game into the memory and starts it.
- **A bare TK-80 can't run it.** It has 1 KB of memory, and eight digits for a screen.
- There is no tape. The file belongs at address 9000 (hex) and starts there.
- MAME runs the processor at 1 MHz, which its makers guessed. A real computer is probably faster.
- The picture is made of 64 by 28 blocks from the letters that look most like them. It is the smaller game that we also made for the ZX81. We drew our own letters for the test, so with the real files it may look a little different.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | **Fixed numbers, not measured in your run.** The computer has no clock, so we measured each scene once in MAME: 1.3, 1.4, 1.3 and 1.6 pictures a second. Only your watch shows the speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `4C86768F`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.5 seconds from the first scene to the result page, full speed is 42, with 15 % of one processor core on average, in MAME.

Full runs in MAME 0.264 on two computers gave the right number. It has not been run in newer versions. Start it with:

```sh
mame tk80bs -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

It has not been run in another emulator, or on a real computer.

<details>
<summary><b>Build</b></summary>

`Z88DK=FOLDER bash source/build.sh "NEC TK-80 Benchmark.bin"` with python3 and z88dk 2.4. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by NEC.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
