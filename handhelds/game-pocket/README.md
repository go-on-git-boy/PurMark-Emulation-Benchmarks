# Game Pocket Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game Pocket Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/game-pocket/Game%20Pocket%20Benchmark.zip)** (14 KB, a cartridge for the Epoch Game Pocket Computer (1984), with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `gamepock.zip`. Six bytes in it start our game and pass on the timer.

**Put it into MAME's rom folder only if you have no `gamepock.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | A field in perspective that flows towards you, hills, clouds, trees and saucers in several sizes, shots and explosions |
| RACE | A road drawn line by line in curves, 8 trees and 6 cars sorted by distance |
| CROWD | 12 runners who bounce off each other and jump, sorted from back to front, on a moving floor |
| BATTLE | A maze seen from inside, one ray for each of the 19 columns, up to 44 steps long, with robots and shots |
| Sound | A tune of 32 notes made by the processor's timer, falling tones for the explosions |

The display has 75 by 64 points, black or white. The processor draws every point itself, so 4 to 6 pictures a second are what the console can do here.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4220 / your measured seconds. 42.2 seconds are full speed. |
| FPS | Pictures a second in the console's own time, **not the speed of the emulator**. Full speed shows 6, 4.2, 6 and 4.2. |
| The number of 8 digits | A number made from everything that moves. **Version 1 has to show `B2190829`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

**It needs a new MAME.** Full runs in 0.289 on a computer gave the right number. 0.264 doesn't start it. Start it with:

```sh
mame gamepock -cart "Game Pocket Benchmark.bin"
```

It was tried on an Anbernic RG35XX SP in MAME. At first the screen stayed black (MAME ran out of memory). With a repaired MAME it now starts, but a whole run hasn't been made.

It has not been run on a real console. MAME is too heavy for slower handhelds. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=gamepock.zip bash source/build.sh "Game Pocket Benchmark.bin"` with python3 alone. The translator for the console's processor (uPD78C06) is our own. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Epoch.

No library is linked in.
