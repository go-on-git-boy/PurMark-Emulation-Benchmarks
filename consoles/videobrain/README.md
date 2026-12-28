# VideoBrain Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download VideoBrain Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/videobrain/VideoBrain%20Benchmark.zip)** (6 KB, a cartridge for the VideoBrain Family Computer (1977), with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `vidbrain.zip`. Three bytes in it start our game.

**Put it into MAME's rom folder only if you have no `vidbrain.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42.6 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4260 / your measured seconds. 42.6 seconds are full speed. |
| FPS | Pictures a second in the console's own time, **not the speed of the emulator**. Full speed shows 20, 15, 20 and 12. |
| The number of 8 digits | A number made from everything that moves. **Version 1 has to show `D25BE7A2`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame vidbrain -cart "VideoBrain Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.0 seconds from the first scene to the result page, full speed is 42.6, with at most 55 % of one processor core, in the core MAME. It has not been run on a real console. On slower handhelds MAME may be too heavy.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by VideoBrain.

No library is linked in.
