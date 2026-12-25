# Studio II Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Studio II Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/studio2/Studio%20II%20Benchmark.zip)** (4 KB, a cartridge for the RCA Studio II (1977), with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `studio2.zip`. Thirteen bytes in it start our game.

**Put it into MAME's rom folder only if you have no `studio2.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.4 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | Six flying things that bounce at the edges, above a base |
| RACE | A road with bends whose edges are drawn again row by row, three cars that come nearer in two sizes, three dashes of the middle line |
| CROWD | Six people who walk and jump on two floors |
| BATTLE | A maze from above, six tanks that look for their way (there is no room for a view from inside in 2 KB) |
| Sound | The console's beeper, one short beep every fourth step |

The picture has 64 by 32 points in black and white. The program draws straight into the visible picture, so things flicker a little. That belongs to the console, not to the emulator.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4240 / your measured seconds. 42.4 seconds are full speed. |
| FPS | Pictures a second in the console's own time, **not the speed of the emulator**. Full speed shows 8.5, 5, 8.5 and 8.5. |
| The number of 8 digits | A number made from everything that moves. **Version 1 has to show `ECEB4351`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame studio2 -cart "Studio II Benchmark.st2"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.8 seconds from the first scene to the result page, full speed is 42.4, with at most 37 % of one processor core, in the core MAME. It has not been run on a real console. On slower handhelds MAME may be too heavy. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=studio2.zip bash source/build.sh "Studio II Benchmark.st2"` with python3 alone. The translator for the console's processor (1802) is our own. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by RCA.

No library is linked in.
