# Atari Lynx Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari Lynx Benchmark.lnx](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/atari-lynx/Atari%20Lynx%20Benchmark.lnx)** (512 KB, for the Atari Lynx)

It plays by itself, needs no button and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| YOUR SPEED | **Speed in per cent = 4217 / your measured seconds.** |
| FPS, LOWEST | New pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. 20 is full speed; FLIGHT's LOWEST shows 19. |
| SPEED | The same pictures a second as a share of 20, scene by scene, and a score out of 1000. |
| SAME RUN CHECK | **Version 3 has to show `22DCF01F`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- A full run on a computer gave the right number in Handy 0.97 bc55d46. No other emulator was tried.
- **It has not been run on a handheld yet**, nor on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by the console's maker.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

Two parts by others are linked into it: the file's head and first small loader of the cc65 library, Copyright (C) 2011 Karri Kaksonen (zlib license), and helpers of the llvm-mos compiler (Apache License 2.0 with LLVM Exceptions).

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
