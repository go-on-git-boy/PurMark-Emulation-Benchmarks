# PC-8001 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NEC PC-8001 Benchmark.cmt](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pc8001/NEC%20PC-8001%20Benchmark.cmt)** (20 KB, a tape file for a NEC PC-8001 with 32 KB)

**The emulator needs the computer's own system file (`n80v110.rom`, `font.rom` and `disk.rom`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, five clouds |
| RACE | a bending road, hills, three cars and three trees in four sizes |
| CROWD | 24 figures that run, jump and push on three floors |
| BATTLE | a maze, a ray for each strip of the picture, eight robots and their shots |

 Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- The FPS on the result page are always the same, because this computer has no clock that a program could read. The time of each step was measured once in MAME and built in. **Only the watch shows the speed.**
- An emulator that doesn't slow the processor down while the picture is fetched needs less than 42 seconds.
- The computer can only beep, so there is one short tone for every picture.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.9, 3.6, 3.2 and 4.3. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `B944D055`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Load the tape in an emulator that takes `.cmt` files: type `MON`, then `L`, then `G8000`. MAME takes only a sound file (`.wav`) made from it. **Loading it from the tape is untested:** our test put the program from the tape file into the memory and started it there.

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "NEC PC-8001 Benchmark.cmt"` on Ubuntu 24.04 with the packages sdcc, python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by NEC.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
