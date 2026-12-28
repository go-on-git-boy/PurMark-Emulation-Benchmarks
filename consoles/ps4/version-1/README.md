# PlayStation 4 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PS4 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps4/version-1/PS4%20Benchmark.zip)** (88 KB, for a PlayStation 4)

Unpack it. In RetroArch with the core shadPS4, open `PS4 Benchmark/eboot.bin`. The file has to keep this name and its folder. No system software and no other file is needed. shadPS4 as a program of its own should open it too, which is untested.

The first seconds are slower, because the emulator translates the program.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer. It should have a graphics chip that knows Vulkan.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the emulator gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second by the console's clock, which shadPS4 lets run in real time, and the fewest in one second. Full speed shows 60, 60, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `49A1429E`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of shadPS4 (0.21.1). That computer had no graphics chip and reached only one to three pictures a second, so **full speed hasn't been seen yet**. On a computer that is far too slow the sound crackles.

It has not been run on a real console, which refuses a file that isn't signed by its maker.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sony.

No library is linked in.
