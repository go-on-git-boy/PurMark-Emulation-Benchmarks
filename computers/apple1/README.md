# Apple I Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Apple I Benchmark.snp](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/apple1/Apple%20I%20Benchmark.snp)** (9 KB, a snapshot for emulators of an Apple I with 16 KB or more)

**The emulator needs the computer's own system file (apple-a1.a1, apple-a2.a2 and s2513.d2), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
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

- **The start line needs a small script of ours:** [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/apple1/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. It puts the game into the memory and starts it.
- **The pictures roll up the screen, and only about every tenth one is shown.** An Apple I can only send letters to its screen, sixty a second, and each one lands at the end of the last line. So the game draws all its pictures in the memory, 64 by 44 blocks each, and sends some of them out as 11 lines of 16 letters: light letters for few blocks, dark ones for many. It is the smaller game that we also made for the ZX81.
- The numbers on the result page count the pictures in the memory.
- The result page takes about four seconds to write. **Stop the watch when its first line appears.**
- Without the script: `mame apple1 -snapshot "Apple I Benchmark.snp"`, then type `300R` and RETURN. That needs the computer's own system file, and **it is untested.**
- The computer was sold with 4 or 8 KB. That is too little for the game.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.1, 3.1, 3.5 and 4.0. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8832B9C6`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame apple1 -exp "" -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 47.9 seconds from the first scene to the result page, full speed is 42. That is about 88 % speed, with at most 62 % of one processor core, in MAME. The time may include the title page, so it may be faster than that.

It has not been run in another emulator, or on a real computer.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Apple I Benchmark.snp"` on Ubuntu 24.04 with the packages cc65, python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Apple.

Parts by others that are linked into it:

- helper routines of the [cc65](https://cc65.github.io/) compiler, under the [zlib license](cc65-LICENSE.txt)
