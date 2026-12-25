# GVM Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download gvm-benchmark.sgs](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gvm/gvm-benchmark.sgs)** (38 KB, for Korean phones of SK Telecom with the game system GVM, which came before GNEX, in the emulator wie)

It runs in the emulator [wie](https://github.com/dlunch/wie):

```sh
wie gvm-benchmark.sgs
```

No system file is needed.

**For the emulator only.** It was made from what wie understands and never tried on a real phone.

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
| Sound | one phone tune (SMAF) for each scene, played by the phone's sound chip |

The picture has 128 by 128 points in the 182 colours that GVM knows. GVM works with numbers of 16 bits only. Each scene always has the same 168 steps, 16 a second, with one picture each. A slow device takes longer for a run.

Each scene has a phone tune. wie plays it through the MIDI device of the computer. Ours had none, so **nobody has heard the tunes yet.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in one real second. Full speed shows 16 in all four scenes. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `98152D8A`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in wie (development version of December 2026, built from its source on Linux) on two computers gave the right number, at full speed. The browser version of wie was not tried.

It has not been run on a handheld or on a real phone.

<details>
<summary><b>Build</b></summary>

`bash source/gvm/build.sh gvm-benchmark.sgs` with python3. This gives exactly the file above. No tool of the makers was used: our own `sgs.py` translates the game into the commands of GVM.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Sinjisoft or SK Telecom.

No library is linked in.
