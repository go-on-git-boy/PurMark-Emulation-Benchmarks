# Vector-06C Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Vector-06C Benchmark.rom](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/vector06/Vector-06C%20Benchmark.rom)** (10 KB, for a Vector-06C with 64 KB, for the memory from 0100)

**MAME needs the computer's own system file (`unboot32k.rt`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. MAME shows 3.1, 2.9, 4.1 and 3.8. MAME leaves out pauses that the real computer makes, so a real Vector-06C and emulators with exact timing show less. |
| CHECK | A number made from everything that moves. **Version 1 has to show `F58E89C1`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

Full runs in MAME 0.264 on a computer gave the right number. Start it with the command below, press F2 and F11 together, then F12:

```sh
mame vector06 -cart "Vector-06C Benchmark.rom"
```

It has not been run in another emulator, or on a real computer. We haven't tried it on a handheld yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by the makers of the Vector-06C.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
