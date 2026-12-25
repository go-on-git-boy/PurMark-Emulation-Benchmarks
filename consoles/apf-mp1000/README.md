# APF MP1000 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download APF MP1000 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/apf-mp1000/APF%20MP1000%20Benchmark.zip)** (7 KB, a cartridge for the APF MP1000 and M1000, with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `apfm1000.zip`. Three bytes in it start our game.

**Put it into MAME's rom folder only if you have no `apfm1000.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | Eight aircraft that bounce and explode, five strips of land that move at different speeds, twelve stars, a ship that shoots |
| RACE | A road with bends, three other cars and eight trees in order of distance, all in three sizes |
| CROWD | Twelve people who walk, jump and meet on three floors, six moving lamps |
| BATTLE | A maze seen from inside, 32 rays for each picture, three robots in three sizes hidden behind the walls |
| Sound | One voice through the console's loudspeaker, which the processor itself switches while it waits for the next picture |

The picture has 64 by 32 coarse points in eight colours. The processor makes the sound itself, so the melody pauses for a moment whenever it draws.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| FPS | Pictures a second in the console's own time, **not the speed of the emulator**. Full speed shows 12, 8.5, 10 and 7.5. |
| The number of 8 digits | A number made from everything that moves. **Version 1 has to show `65656E28`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame apfm1000 -cart "APF MP1000 Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.5 seconds from the first scene to the result page, full speed is 42, with at most 38 % of one processor core, in the core MAME. It has not been run on a real console. On slower handhelds MAME may be too heavy. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=apfm1000.zip bash source/build.sh "APF MP1000 Benchmark.bin"` with python3 alone. The translator for the console's processor (6800) is our own. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by APF.

No library is linked in.
