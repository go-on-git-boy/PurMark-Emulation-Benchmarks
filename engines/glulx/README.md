# Glulx Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download glulx-benchmark.gblorb](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/glulx/glulx-benchmark.gblorb)** (555 KB, for Glulx, the 32-bit successor of the Z-machine for text games with pictures and sound)

Open it in a Glulx player that shows pictures, for example Gargoyle. The picture fits itself to the window. Without pictures or a timer the game only says so.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, 80 ships that all look for hits with each other, 100 flakes |
| RACE | a road with bends, 24 cars that overtake each other and 80 trees, sorted by distance |
| CROWD | 90 figures that jump and push each other, 80 crystals, layers that move at different speeds, water |
| BATTLE | a maze seen from inside, one ray for each of 160 strips of the picture, bricks, a floor with squares, 28 robots that look for the player through the maze, up to 100 sparks |

The player scales all pictures while it runs, up to several hundred in a scene, and draws up to some thousand coloured boxes. Each scene has 315 steps, whatever the speed, 30 a second. There are four tunes, and noises for hits.

## The result page

| Name | Meaning |
|---|---|
| FPS | Pictures a second of **real time**. Full speed shows 29.9 or 30.0 everywhere. |
| SLOWEST PICTURE, MS | The longest time for one picture, in thousandths of a second. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `14A82513`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on two computers gave the right number and 30.0 pictures a second in Gargoyle 2023.1, with both of its Glulx players, Glulxe and Git.

It has not been run on a handheld. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh glulx OUT.gblorb` on Ubuntu 24.04 with inform6-compiler, python3, Pillow, numpy and ffmpeg. This gives exactly the file above. Inform's library isn't used.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and tunes were all made for our benchmark games. It isn't made or approved by the makers of Glulx.

No library is in the file.
