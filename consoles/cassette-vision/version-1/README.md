# Cassette Vision Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Cassette Vision Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/cassette-vision/version-1/Cassette%20Vision%20Benchmark.zip)** (6 KB, a cartridge for the Epoch Cassette Vision (1981))

Open the .zip as it is. If your player can't do that, unpack it and open the `.bin777` file. No BIOS is needed. It holds the program (`.bin777`) and its pictures (`.ptn777`). If you unpack them, keep both in one folder with the same name.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS | Pictures a second in the console's own time for FLIGHT, RACE, CROWD and BATTLE, **not the speed of the emulator**. Full speed shows 60, 60, 60 and 38. The last one is the console's own limit. |
| CHECK | A number made from everything that moves. **Version 1 has to show `3A0D3344`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of PD777 (1.01.01). We found no other emulator for this console.

- **The original core may be too slow on an Anbernic RG35XX SP.** That is not a measurement.
- The original core works through about four pictures at a time. In a player that doesn't wait for the display, the game can run about four times too fast.
- The original core gives its sound in a way that not every player supports ("audio callback"). Without it the game is silent.
- It gave the right number too.

It ran on one handheld, an Anbernic RG35XX SP with our own system, in our [faster core](https://github.com/go-on-git-boy/h700-core-pack): 42.5 seconds instead of 42.0, with at most 21 % of one processor core, and the right check number. It has not been run on a real Cassette Vision.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Epoch.

No library is linked in.
