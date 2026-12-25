# Sega Model 3 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Sega Model 3 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/sega-model-3/Sega%20Model%203%20Benchmark.zip)** (61 KB, for the Sega Model 3, an arcade board with a PowerPC processor and two Real3D chips)

Unpack this zip, but not the zip in it. In that folder start Supermodel:

```sh
supermodel model3bench.zip -game-xml-file=model3bench.xml
```

The small XML file tells Supermodel about our game. Without it Supermodel says that it doesn't know the set. The game has names of its own, so it can't be mixed up with a real one. MAME starts only the Model 3 games it knows.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 43.4 seconds.

![The four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | 190 aircraft over land and water |
| RACE | 40 cars on a road with houses and trees |
| CROWD | 54 figures and glowing crystals |
| BATTLE | 40 robots in a maze, explosions, moving light |

This is our [PC 3D Benchmark](../../computers/windows-pc-3d/) as a program for this board, set to what the board holds at 28.8 pictures a second. The board's own sound processor plays the tune and the noises.

## The result page

| Name | Meaning |
|---|---|
| 4337 / SECONDS | Divide 4337 by your measured seconds to get the speed in per cent. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 28.8 in every scene. |
| COULD DO | Pictures a second that the emulated processor could prepare if it didn't have to wait. Ours showed 80, 142, 81 and 66. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `63A6F003`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in Supermodel (source of 2026-03-01) on a computer gave the right number with both of its drawing engines. That copy was built with one addition that saves pictures and sound. The ready-made program didn't start on our test computer.

With `-legacy3d` all models of one kind have the same colour, and a scene's name can lack letters. The normal engine is right. Where glass lies over glass only the nearest one is seen.

It has not been run on a real board, and wouldn't start there: the start program sets up only what the emulator asks for. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with gcc-powerpc-linux-gnu, gcc-m68k-linux-gnu and python3. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sega.

No library is linked in.
