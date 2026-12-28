# Wii U Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Wii U Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/wii-u/Wii%20U%20Benchmark.zip)** (346 KB, for a Nintendo Wii U)

Unpack it. Open the `.rpx` in the emulator Cemu (File, Load). No system file and no keys are needed. The `.wuhb` is the same program for a real Wii U with Aroma, untested there.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the emulator gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FPS | Pictures a second of **real time**. 60 is full speed. |
| SPEED | The same in per cent of 60. |
| SCORE | 1000 at full speed: 1000 x the geometric mean of FPS / 60 over the four scenes. More than that is possible only without the emulator's speed limit. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `BD92CB59`** and turns green. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in the official x86 libretro core of Cemu, with OpenGL. That computer had no graphics chip and reached only one or two pictures a second, so **full speed hasn't been seen yet**.

It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- [wut](https://github.com/devkitPro/wut), newlib and libgcc ([their licenses](LICENSES-LIBRARIES.txt))
