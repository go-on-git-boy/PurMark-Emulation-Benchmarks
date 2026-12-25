# Sinclair QL Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Sinclair QL Benchmark.rom](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/ql/Sinclair%20QL%20Benchmark.rom)** (16 KB, a cartridge for a Sinclair QL with 128 KB)

**The emulator needs the computer's own system file (`ql.js 0000.ic33`, `ql.js 8000.ic34` and `ipc8049.ic24`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

**For MAME take the other file,** see "Where it runs".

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

**The game is silent.** The QL has a second processor for sound and keys, which the game leaves alone. Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- It was made for the European QL with 50 pictures a second.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 1.5, 2.6, 2.5 and 2. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `7B91BDE0`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. **MAME needs the other file, [Sinclair QL Benchmark (MAME).rom](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/ql/Sinclair%20QL%20Benchmark%20%28MAME%29.rom),** because it reads the wrong half of a 16 KB cartridge. That file holds the same 16 KB twice. Start it with:

```sh
mame ql -cart "Sinclair QL Benchmark (MAME).rom"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 45 to 49 seconds from the first scene to the result page, full speed is 42. That is about 89 % speed, with at most 99 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Sinclair QL Benchmark.rom"` on Ubuntu 24.04 with the packages gcc-m68k-linux-gnu, gcc, python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Sinclair.

No library is linked in.
