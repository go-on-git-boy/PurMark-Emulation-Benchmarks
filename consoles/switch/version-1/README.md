# Switch Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Switch Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/switch/version-1/Switch%20Benchmark.zip)** (2.4 MB, for a Nintendo Switch)

Unpack it and open the `.nro` in the emulator like a game. The emulators Ryubing and Eden started it without keys and without the console's system software. A real Switch would start it from the homebrew menu, untested.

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
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `E857A7F6`** and turns green. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in Ryubing 1.3.3. That computer had no graphics chip and reached only one or two pictures a second, so **full speed hasn't been seen yet**.

It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- [libnx](https://github.com/switchbrew/libnx), Mesa, libdrm_nouveau, glad, newlib, libgcc and libstdc++ ([their licenses](LICENSES-LIBRARIES.txt))
