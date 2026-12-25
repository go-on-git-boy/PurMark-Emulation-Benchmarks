# Casio PV-1000 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Casio PV-1000 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/pv-1000/Casio%20PV-1000%20Benchmark.bin)** (32 KB, a cartridge for the Casio PV-1000)

No BIOS is needed. **It needs a new MAME:** 0.289 works, and 0.264 crashes with every cartridge of this size.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.5 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | sky and land that slide under the ship, 13 ships and saucers that push each other, 5 flakes |
| RACE | a road in 24 lines that bends, 8 cars and 14 trees in six sizes |
| CROWD | 12 figures that run, jump and push each other on floors that move at three speeds, 5 crystals, water in waves |
| BATTLE | a maze, one ray for each of 28 columns, 10 robots, 7 sparks |
| Sound | three square waves. The console has no noise, the third voice jumps about instead |

Sound: three voices. The console can show only squares of 8 by 8 points out of the cartridge, so the game draws a coarse picture of 56 by 46 points. A new picture appears from top to bottom, because the console has no memory for a second one. That is not a fault. Each scene always has the same steps, whatever the speed.

**The few pictures a second are what the console can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4250 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.9, 3.9, 3.8 and 2. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `B5E3BB7B`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 (RetroArch's official x86 core) on a computer gave the right number. Start it with:

```sh
mame pv1000 -cart "Casio PV-1000 Benchmark.bin"
```

On slower handhelds MAME may be too heavy.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.1 seconds from the first scene to the result page, full speed is 42.5, with at most 41 % of one processor core, in the core MAME. It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh pv "Casio PV-1000 Benchmark.bin"` on Ubuntu 24.04 with sdcc 4.2, python3 and python3-pil. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and sounds were all made for our benchmark games. It isn't made or approved by Casio.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
