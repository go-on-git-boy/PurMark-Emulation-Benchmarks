# EXL 100 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download EXL100 Benchmark.rom](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/exl/EXL100%20Benchmark.rom)** (32 KB, a cartridge of 32 KB for the Exelvision EXL 100)

**The emulator needs the computer's own system file (exl100in.bin and exl100_7041.bin), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | lines on the ground that run together at the horizon, hills, stars, an aeroplane |
| RACE | a bending road drawn line by line, hills, three cars and your own |
| CROWD | 12 figures that run and shoot on two floors |
| BATTLE | a corridor of 16 columns, two robots |

Sound: a short tone with every picture, over the computer's loudspeaker. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- It is a smaller game than the ones for other computers, because this one has only 2 KB of memory. The picture has 64 by 32 points in seven colours.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| Numbers beside the scenes | Pictures a second in the computer's own time, **not the speed of the emulator**. Full speed shows 12.0, 12.0, 15.0 and 12.0. |
| OK, with a number | A number made from everything that moves. **Version 1 has to show `631DB82A`** and "OK". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame exl100 -cart "EXL100 Benchmark.rom"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, with 78 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "EXL100 Benchmark.rom"` with python3. This gives exactly the file above. Our own small program in `source/tiny` turns the game into the processor's code.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Exelvision.

No library is linked in.
