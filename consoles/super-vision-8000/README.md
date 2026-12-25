# Super Vision 8000 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Super Vision 8000 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/super-vision-8000/Super%20Vision%208000%20Benchmark.bin)** (4 KB, a cartridge for the Bandai Super Vision 8000 (1979))

The console has no program of its own, so no other file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | Two ranges of land that move at different speeds, and eight ships at any point of the screen |
| RACE | A road with bends, calculated line by line, five other cars that grow as they come near, a town |
| CROWD | Fifty dancers in three poses and three colours, sixteen lamps that jump with the music |
| BATTLE | Four walking machines, 34 sparks that fall in a curve, a town |
| Sound | Melody, bass and drum on the console's sound chip |

The picture has 128 by 96 points in four colours. The processor draws everything into the visible picture, so things flicker a little. That belongs to the console, not to the emulator. Each scene has 315 steps, 30 a second.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| REAL FPS, LOWEST | Pictures a second in the **console's own time**, and the fewest in one second, **not the speed of the emulator**. The console manages 17.6, 14.9, 11.6 and 23.6, and a slow emulator shows the same. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `5741549C`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on a computer gave the right number, and so did a second emulator of the processor (`source/ref.py`). Start it with:

```sh
mame sv8000 -cart "Super Vision 8000 Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.8 seconds from the first scene to the result page, full speed is 42, with at most 63 % of one processor core, in MAME.

The colours of this console are partly guesses in MAME, so a real one may look different. It has not been run on a real console. MAME is too heavy for slower handhelds. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` with python3 and the assembler of sdcc 4.2.0 (Ubuntu 24.04: package sdcc). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Bandai.

No library is linked in.
