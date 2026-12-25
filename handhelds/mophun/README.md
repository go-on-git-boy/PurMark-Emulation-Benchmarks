# Mophun Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download load.mpn](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/mophun/load.mpn)** (192 KB, for Mophun, the game system of phones such as the Sony Ericsson T300 and T610, in the emulator MoRePhun)

Put the file into an empty folder and start the emulator [MoRePhun](https://github.com/luca1991/morephun) from that folder. **Keep the name `load.mpn`,** because MoRePhun opens no other. No system file is needed.

**For the emulator only.** The picture has 160 by 120 points in 256 colours, shown four times as wide and high. That is more than the screen of any Mophun phone, and it was never tried on one.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, trees, saucers, clouds, shots and explosions |
| RACE | a road with curves, trees and cars |
| CROWD | 30 figures that push each other, sorted by depth |
| BATTLE | a walk through a maze with robots |

Each scene always has the same 168 steps, 16 a second, with one picture each. A slow device takes longer for a run. The game is silent, because MoRePhun has no sound.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in one real second. Full speed shows 16 in all four scenes. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `2E006493`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MoRePhun (version of July 2021, built from its source on Linux) on two computers gave the right number, at full speed.

It has not been run on a handheld or on a real phone.

<details>
<summary><b>Build</b></summary>

`bash source/mophun/build.sh load.mpn` on Ubuntu 24.04 with gcc-riscv64-unknown-elf and python3. This gives exactly the file above. There is no free compiler for the processor that Mophun phones imitate. So the game is compiled for a RISC-V processor, and our own `rv2pip.py` translates the result.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Synergenix or Sony Ericsson.

No library is linked in.
