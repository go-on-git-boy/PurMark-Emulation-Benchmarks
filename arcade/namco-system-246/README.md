# Namco System 246 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download System 246 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/namco-system-246/System%20246%20Benchmark.zip)** (193 KB, for the Namco System 246, an arcade board built from PlayStation 2 parts)

Unpack it. It needs the program Play!, not its RetroArch core, which has no arcade part.

1. Copy `bench246.arcadedef` into the folder `arcadedefs` of Play! (Windows: beside the program, Linux: `/usr/local/share/arcadedefs`).
2. Copy `bench246.zip` as it is into the arcade ROM folder of Play! (see Options, Settings).
3. Start "System 246 Benchmark" from the arcade list, or with `Play --arcade bench246`.

The game has a name of its own, so it can't be mixed up with a real one. MAME knows the board, but can't run it yet.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Full speed |
|---|---|
| FLIGHT: land, sea and ships | 60 |
| RACE: cars, a road and a mirror | 60 |
| CROWD: dancers on a shining floor | 30 |
| BATTLE: machines, fire and smoke | 30 |

It is our [PlayStation 2 Benchmark](../../consoles/ps2/) as the memory card that this board starts from. The scenes are the same.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | Divide 4200 by your measured seconds. 42 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 60, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `F1A33506`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number with the code of Play! 0.30. For that its RetroArch core was built with one added line that lets it open arcade games. The program Play! itself, unchanged, started the game from the two folders above, but was only watched into the last scene.

It has not been run on a real board, which only starts cards signed by the maker. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with python3 and Docker. It uses the image ps2dev/ps2dev at a fixed version.  Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Namco or Sony. The words "Sony PS2 Memory Card Format" at the start of the card are the mark of that format.

Parts by others that are linked into it:

- parts of [ps2sdk](https://github.com/ps2dev/ps2sdk), Copyright ps2dev, licensed under the [Academic Free License version 2.0](ps2sdk-LICENSE.txt)
- the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
