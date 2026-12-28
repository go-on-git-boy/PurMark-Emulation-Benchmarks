# PlayStation 5 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PS5 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps5/PS5%20Benchmark.zip)** (89 KB, for a PlayStation 5)

Unpack it. In the emulator SharpEmu open `PS5 Benchmark/eboot.bin`. The file has to keep this name and its folder. No system software and no other file is needed.

The first seconds are slower, because the emulator translates the programs of the graphics chip.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer. It needs a graphics chip that knows Vulkan.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the emulator gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second by the console's clock, which SharpEmu lets run in real time, and the fewest in one second. Full speed shows 60 in every scene. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8BEFA07F`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Three full runs on a computer gave the right number in SharpEmu (source of 24 December 2026, commit 895300e).

**No run with unchanged programs on a real graphics chip has been tried yet.** Our test computer has no graphics chip. Its software driver (Mesa lavapipe 25.2.8) has a fault that stops this game at the first picture, so we repaired the driver for the test. We also changed which colour format the emulator chooses for its window. The game itself wasn't changed.

- That computer reached less than one picture a second, so **full speed hasn't been seen yet**. The numbers in the picture above say nothing about the emulator.
- In BATTLE a full run there showed only two or three pictures. The two above come from a version that repeats this scene.
- With some Linux drivers the pictures can be too bright and pale. That comes from the colour format of the window, not from the game.
- On a computer that is far too slow the sound can stay silent for some seconds at the start of a scene.

It has not been run in Windows, in another emulator, or on a real console, which refuses a file that isn't signed by its maker.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sony.

No library is linked in.
