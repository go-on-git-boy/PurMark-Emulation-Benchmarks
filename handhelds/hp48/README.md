# HP 48 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download hp48gx.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/hp48/hp48gx.zip)** (23 KB, for the calculator HP 48GX of 1993, in MAME)

**Don't unpack or rename the download.** Put it alone in a folder:

```sh
mame hp48gx -rompath FOLDER
```

**The file name belongs to another thing.** MAME starts this calculator only with a file of this name, so the game takes the place of the calculator's own program. Nothing of Hewlett-Packard's is inside, and no system file is needed. MAME warns about a wrong check sum. **If you have a real file with this name, keep it, and don't put ours in its place.**

**For emulators only.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads | Pictures a second |
|---|---|---|
| FLIGHT | a land in perspective, 16 trees, 8 saucers, clouds, shots and explosions | 16 |
| RACE | a road with curves, trees and 12 cars | 10.7 |
| CROWD | 16 figures that push each other, sorted by depth, and 4 fans | 10.7 |
| BATTLE | a walk through a maze with 4 robots, 34 rays for each picture | 8 |

The picture has 131 by 64 points, black or empty. MAME mixes the last few pictures, so moving things can look gray. Each scene always has the same steps with one picture each, and a slow device takes longer for a run. The music is one voice.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in the worst second of each scene. Full speed shows 16, 10, 10 and 08. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `ABAAF3D7`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number, at full speed.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 45.3 seconds from the first scene to the result page, full speed is 42. That is 93 % speed, with at most 23 % of one processor core, in MAME.

It has not been run on a real calculator. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh hp48gx.zip` with python3. This gives exactly the file above. The assembler for the calculator's processor is our own.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Hewlett-Packard.

No library is linked in.
