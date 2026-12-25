# Adventure Vision Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Adventure Vision Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/adventure-vision/Adventure%20Vision%20Benchmark.zip)** (6 KB, a cartridge for the Entex Adventure Vision (1982), with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `advision.zip`. It holds two small programs: one starts our game, the other plays its notes.

**Put it into MAME's rom folder only if you have no `advision.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | Twelve aircraft that bounce and explode, two rows of hills at two speeds, stars, three ships, one of them shoots |
| RACE | A road with bends, trees and lamps that come nearer, five other cars in three sizes, hills |
| CROWD | Sixteen people who walk and jump on three floors, lamps |
| BATTLE | A maze seen from inside: thirty rays for each picture, walls with four patterns over the whole height, and a robot in three sizes that the walls hide |
| Sound | A tune, one voice. The console's sound processor plays each note from a small program of ours in the start file |

The console has one row of 40 red lights and a turning mirror. The mirror turns 14 times a second, so more pictures aren't possible. After columns 50 and 100 there is a slightly wider gap. That belongs to the game, not to the emulator.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| FPS | Pictures a second in the console's own time, **not the speed of the emulator**. Full speed shows 14 in every scene. |
| The number of 8 digits | A number made from everything that moves. **Version 1 has to show `59F35171`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame advision -cart "Adventure Vision Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.5 seconds from the first scene to the result page, full speed is 42, with at most 60 % of one processor core, in the core MAME. It has not been run on a real console. On slower handhelds MAME may be too heavy. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=advision.zip bash source/build.sh "Adventure Vision Benchmark.bin"` with python3 alone. The translator for the console's processor (8048) is our own. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Entex.

No library is linked in.
