# Gamate Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Gamate Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gamate/Gamate%20Benchmark.zip)** (56 KB, for the Bit Corporation Gamate, with our own start file)

Unpack it. The console starts through a file of its own, which is copyrighted and not in this download. In its place we made `gamate.zip`. It says one word to the lock in the cartridge and starts our game, no other games. The word is the maker's name, because the lock asks for exactly that.

**Put it into MAME's rom folder only if you have no `gamate.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land that slides under the ship, 12 ships and saucers that push each other, 9 flakes |
| RACE | a road in 32 lines that bends, 8 cars and 13 trees in six sizes |
| CROWD | 19 figures that run, jump and push each other on floors that move at three speeds, 6 crystals, water in waves |
| BATTLE | a maze, one ray for each of 40 columns, 14 robots, 10 sparks |
| Sound | three voices and noise |

Sound: three voices and noise. A new picture appears from top to bottom, because the console has no memory for a second one. That is not a fault. Each scene always has the same steps, whatever the speed.

**The few pictures a second are what the console can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4220 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 7, 7, 7 and 4. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `5F819F7B`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame gamate -cart "Gamate Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.1 seconds from the first scene to the result page, full speed is 42.2, with at most 52 % of one processor core, in MAME.

It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos BOOT=gamate.zip bash source/build.sh gam "Gamate Benchmark.bin"` on Ubuntu 24.04 with llvm-mos (clang 24), python3 and python3-pil. Two builds on the computer where it was made gave the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and sounds were all made for our benchmark games. It isn't made or approved by Bit Corporation.

Parts by others that are linked into it:

- a few small routines of the [llvm-mos](https://github.com/llvm-mos/llvm-mos) compiler (Apache License 2.0 with LLVM exceptions, which asks for nothing in finished programs)
