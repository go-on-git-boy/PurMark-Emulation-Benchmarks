# Acorn Archimedes Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Archimedes Benchmark.adf](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/archimedes/Archimedes%20Benchmark.adf)** (800 KB, a disc for an Acorn Archimedes with 1 MB or more)

**The emulator needs the computer's own system file (`0277,022-02.rom` to `0277,025-02.rom`, or those of RISC OS), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

**The disc itself is untested,** see "Where it runs".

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

Sound: three voices and a drum. Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- It ran as an A310 (ARM2 with 8 MHz), with 256 colours.
- Screen, clock and sound are asked for through the computer's own system. In the test our small start file answered. The real system takes some time itself, so it can show a little less than these numbers.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 8.3, 12.5, 12.5 and 8.3. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `C1DB4BDF`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. **The disc is untested.** Our test put the program straight into the memory and started it there. Nothing has read the disc yet. It is meant to start like this: `mame aa310 -flop "Archimedes Benchmark.adf"`, then hold shift while resetting the computer, or open the file `Benchmark` on it. The program alone is [Benchmark,ff8](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/archimedes/Benchmark%2Cff8).

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Archimedes Benchmark.adf"` on Ubuntu 24.04 with the packages gcc-arm-none-eabi, python3 and python3-pil. This gives exactly the files above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Acorn.

No library is linked in.
