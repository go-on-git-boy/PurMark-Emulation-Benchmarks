# ExEn Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download exen-benchmark.exn](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/exen/exen-benchmark.exn)** (47 KB, for European phones with the game system ExEn, in the emulator exen-reloaded)

It runs in the emulator [exen-reloaded](https://github.com/zdiemer/exen-reloaded), as a program of its own:

```sh
exen-reloaded exen-benchmark.exn
```

or in RetroArch with the libretro core of the same emulator (not tried in RetroArch itself).

The emulator takes the phone's library from `gensimu.exe`, an old program of In-Fusio that comes with the emulator. Nothing of it is in this benchmark.

**For the emulator only.** It was made from the description that comes with the emulator and never tried on a real phone.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, 32 trees, 8 saucers, clouds, shots and explosions |
| RACE | a road with curves, trees and 12 cars |
| CROWD | 30 figures that push each other, sorted by depth |
| BATTLE | a walk through a maze with 4 robots |
| Sound | one phone tune for each scene, one note at a time |

The picture has 132 by 176 points in 256 colors. Each scene always has the same 168 steps, 16 a second, with one picture each. A slow device takes longer for a run.

The sound was recorded and measured: it plays in all four scenes and is silent on both pages. **Nobody has listened to it yet.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in one real second. Full speed shows 16 in all four scenes. exen-reloaded counts time by a clock of its own, so there it only shows that no picture is left out: use a watch. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `04BDC72A`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in exen-reloaded 0.2.0 (built from its source on Linux) gave the right number, in its command-line program and in its libretro core. Both share the same inside. No second emulator was found.

It has not been run on a handheld or on a real phone.

<details>
<summary><b>Build</b></summary>

`bash source/exen/build.sh exen-benchmark.exn` with python3. This gives exactly the file above. No tool of the maker was used: our own `nexe.py` translates the game into the commands of ExEn.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by In-Fusio.

No library is linked in.
