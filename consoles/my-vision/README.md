# My Vision Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download My Vision Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/my-vision/My%20Vision%20Benchmark.bin)** (24 KB, a cartridge for the Nichibutsu My Vision)

No BIOS is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land whose stripes get new colours all the time, 20 ships and saucers that push each other, 24 flakes |
| RACE | a road with three bends, stripes in new colours, 7 cars and 12 trees in six sizes |
| CROWD | 32 figures that run, jump and push each other on floors, 8 crystals |
| BATTLE | a maze, one ray for each of 32 columns, 13 robots, 11 sparks |
| Sound | three voices and noise |

Sound: three voices and noise. Each scene always has the same steps, whatever the speed. The game is made from our SG-1000 Benchmark.

The console shows only four things in front on one line, and 32 in all, so many of them flicker or are missing. That is the console, not a fault.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4220 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 12, 15, 30 and 6. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `131906C6`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and 0.289 on a computer gave the right number. Start it with:

```sh
mame myvision -cart "My Vision Benchmark.bin"
```

On slower handhelds MAME may be too heavy.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.2 seconds from the first scene to the result page, full speed is 42.2, with at most 22 % of one processor core, in the core JollyCV. It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh mv "My Vision Benchmark.bin"` on Ubuntu 24.04 with sdcc (4.2), python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and sounds were all made for our benchmark games. It isn't made or approved by Nichibutsu.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
