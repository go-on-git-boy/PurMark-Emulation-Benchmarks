# Casio Loopy Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Casio Loopy Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/casio-loopy/Casio%20Loopy%20Benchmark.zip)** (212 KB, for the Casio Loopy, with our own start file)

Unpack it. The console starts through a file of its own, which is copyrighted and not in this download. In its place we made `casloopy.zip`. It does nothing but start our game.

**Put it into MAME's rom folder only if you have no `casloopy.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land that slides under the ship in 104 lines, 40 ships and saucers that push each other, 60 flakes, clouds in front |
| RACE | a road that bends, new in every line, 20 cars and 60 trees in six sizes |
| CROWD | 80 figures that run, jump and push each other on floors that move at three speeds, 24 crystals, water in waves |
| BATTLE | a maze with stone pictures on the walls, one ray for each of 64 columns, 18 robots, 40 sparks |
| Sound | none: MAME doesn't play this console's sound chip, so the game is silent |

**The game is silent,** because MAME can't play this console's sound chip. Each scene always has the same steps, whatever the speed.

**The few pictures a second are what the console can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4220 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30, 30, 30 and 20. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `406EAE18`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame casloopy -cart "Casio Loopy Benchmark.bin"
```

On slower handhelds MAME may be too heavy.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.6 seconds from the first scene to the result page, full speed is 42.2, with at most 63 % of one processor core, in the core Gloopy. It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=casloopy.zip bash source/build.sh loopy "Casio Loopy Benchmark.bin"` on Ubuntu 24.04 with gcc-sh-elf (13.2), python3 and python3-pil. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and sounds were all made for our benchmark games. It isn't made or approved by Casio.

Parts by others that are linked into it:

- small arithmetic routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
