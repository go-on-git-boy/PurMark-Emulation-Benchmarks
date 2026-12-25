# Bally Astrocade Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Bally Astrocade Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/astrocade/Bally%20Astrocade%20Benchmark.zip)** (11 KB, a cartridge for the Bally Astrocade, with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `astrocde.zip`, four bytes that jump into the cartridge.

**Put it into MAME's rom folder only if you have no `astrocde.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 18 ships and saucers that push each other, a ship of ours, two clouds, land in stripes that runs under them |
| RACE | a road that bends, 6 cars and 8 trees in several sizes, stripes that run towards us |
| CROWD | 21 figures that run, jump and push each other on three floors |
| BATTLE | a maze, one ray for each of 40 columns, 6 robots that are as tall as they are near |
| Sound | three voices and noise of the console's own chip |

The console has only 4 KB of memory, and the picture lies in it too, so 496 bytes were left for everything else. It draws straight onto the screen it is showing, so things can flicker, as in its own games.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 12, 15, 12 and 6.7. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `C3E5E551`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame astrocde -cart "Bally Astrocade Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.9 seconds from the first scene to the result page, full speed is 42, with at most 99 % of one processor core, in the core MAME. It has not been run on a real console. On slower handhelds MAME may be too heavy. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=astrocde.zip bash source/build.sh "Bally Astrocade Benchmark.bin"` on Ubuntu 24.04 with sdcc and python3. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Bally.

No library is linked in.
