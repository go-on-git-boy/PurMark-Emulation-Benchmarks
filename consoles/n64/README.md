# N64 Benchmark, version 5

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download N64 Benchmark.z64](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/n64/N64%20Benchmark.z64)** (3 MB, for the Nintendo 64, NTSC)

A run takes **46 seconds** at full speed, from the title page to the results.

It plays by itself, needs no button and stays on its result page.

![The title page, the four scenes and the result page](pictures.png)

*The numbers in this picture are from a busy computer, not from a handheld.*

## The result page

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game reads the clock that some N64 cartridges have. Emulators give it the device's own time, so it stays right when the emulator is slow. |
| LOWEST | The fewest pictures in one real second. |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 60.0, unless the emulated console itself is too slow. |
| SCORE | 1000 x the geometric mean of REAL FPS / 60 over the four scenes. **1000 is full speed.** |
| LAST TIME, BEST SCORE | Kept in the cartridge's save memory. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 5 has to show `A92DDF01`**. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.**

It can't show pictures that the emulator leaves out.

## Where it runs

- It needs an emulator that imitates the graphics and sound microcode (called HLE, the usual setting). With exact microcode (LLE) and on a real console there is no picture.
- Full runs on computers gave the right number and 60.0 GAME FPS in Mupen64Plus-Next: the official x86 build, and our faster arm64 build from the [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack).
- **It doesn't start in ParaLLEl N64**, which doesn't accept our own start program.
- How long the graphics chip takes isn't in this number.
- **Version 5 ran on an Anbernic RG35XX SP** on 2026-12-28, with release 7 of our faster core and its option "Split Driver: Run Ahead" turned on, at about two thirds speed: score 661 of 1000 (mean of three runs), with the right check number. With that option the controls act one picture later. The release before scored 556.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

The compiler adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no conditions for the result).
The text "RSP Gfx ucode F3DEX fifo 2.08" is in the program because emulators recognise the kind of drawing commands by it. Only the text is there, no code.
