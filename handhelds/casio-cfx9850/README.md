# Casio CFX-9850 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download cfx9850.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/casio-cfx9850/cfx9850.zip)** (38 KB, for the calculator Casio CFX-9850G of 1996, in MAME)

**Don't unpack or rename the download.** Put it alone in a folder:

```sh
mame cfx9850 -rompath FOLDER
```

**The file names belong to another thing.** MAME starts this calculator only with files of these names, so the game takes the place of the calculator's own program. Nothing of Casio's is inside, and no system file is needed. MAME warns about wrong check sums and says that the machine isn't finished in it. **If you have a real file with this name, keep it, and don't put ours in its place.**

**For emulators only.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | fields in perspective, 32 trees, 8 saucers, clouds, shots and explosions |
| RACE | a road with curves, trees and 12 cars |
| CROWD | 30 figures that push each other, sorted by depth, and 4 fans |
| BATTLE | a walk through a maze with brick walls and 4 robots, 32 rays for each picture |

The picture has 128 by 64 points in the four colours of the display. The scenes last 11, 10, 11 and 10 seconds and always have the same steps with one picture each, 20 a second. A slow device takes longer for a run. The calculator has no sound.

MAME doesn't know how fast this calculator's processor really is. A real one would be slower, probably by a lot.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in the worst second of each scene. Full speed shows 20 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `D51C5983`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number, at full speed.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but a little too slow:** 43.8 seconds from the first scene to the result page, full speed is 42. That is 96 % speed, with at most 24 % of one processor core, in MAME.

It has not been run on a real calculator.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh cfx9850.zip` with python3. This gives exactly the file above. The assembler for the calculator's processor is our own.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Casio.

No library is linked in.
