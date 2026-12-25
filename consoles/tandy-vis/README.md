# Tandy VIS Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Tandy VIS Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/tandy-vis/Tandy%20VIS%20Benchmark.zip)** (131 KB, a disc image with our own start file, for a Tandy or Memorex VIS)

Unpack it. Put `start-file/vis.zip` into MAME's `roms` folder without unpacking that one, and start MAME with the disc image:

```sh
mame vis -cdrom "Tandy VIS Benchmark.iso"
```

**If you already have a `vis.zip`, keep it in another place and don't overwrite it.** Ours holds only a small start program made by us, which reads the game from the disc. MAME warns about wrong check sums. That is expected. The disc needs our start program: the console's own system looks for Windows files, and there are none on it.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, clouds, 36 ships and saucers that turn and hit each other, 60 flakes |
| RACE | a road with bends, every line new, 16 cars and 60 trees in several sizes, sorted by distance |
| CROWD | 90 figures that jump and push each other, 24 crystals, parts of the picture that move at different speeds, water in waves |
| BATTLE | a maze seen from inside, 80 rays and as many textured slices of wall, 30 robots, 50 sparks |
| Sound | two tunes of own notes on the FM chip: two leads, bass and its drums |

The picture has 320 by 200 points in 256 colours. The console has no chip for moving figures, so its processor paints every picture anew. The screen is black for a moment while a scene is loaded from the disc. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30, 30, 20 and 15. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `640D2E0A`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on two computers gave the right number.

It has not been run in another emulator, on a handheld or on a real console. A real one would probably be slower, because MAME leaves out some waiting for the picture memory and the disc drive. Nobody has listened to its sound yet, only its loudness was measured. The short click at the very start comes before the game runs.

<details>
<summary><b>Build</b></summary>

`WATCOM=<folder> BOOT=vis.zip bash source/build.sh "Tandy VIS Benchmark.iso"` with [Open Watcom 2](https://github.com/open-watcom/open-watcom-v2), nasm, python3, Pillow and numpy. Two builds on the computer where it was made gave the same files. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Tandy or Memorex.

No library is linked in.
