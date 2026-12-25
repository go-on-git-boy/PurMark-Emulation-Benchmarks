# TI-89 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ti89.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/ti-89/ti89.zip)** (14 KB, for the TI-89 calculator in MAME)

**Don't unpack the download and don't rename it.** The zip is the game, and it takes the place of the calculator's own programs. Put it into MAME's rom folder and start the system `ti89` without any other file.

**If you have a real `ti89.zip` there, keep it somewhere else first.** MAME warns about a wrong check sum and starts the game all the same.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 32 trees, 8 saucers and clouds over land in perspective, our ship and its shots, near things twice as large |
| RACE | a road that bends, 32 trees beside it and 12 other cars in several sizes |
| CROWD | 30 figures that run, jump and push each other over a moving floor |
| BATTLE | a maze, one ray for each of 40 columns, 4 robots that are as tall as they are near |
| Sound | none: the calculator has no loudspeaker |

The picture is black and white, on 160 by 100 points. The processor draws everything itself.

**The few pictures a second are what the calculator can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures a second in the calculator's own time, **not the speed of the emulator**. Full speed shows 16 in all four scenes. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `FF0A1325`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and 0.289 on a computer gave the right number. Start it with:

```sh
mame ti89
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, with at most 44 % of one processor core, in MAME.

It has not been run on a real calculator. MAME is too heavy for slower handhelds. **Don't put this file on a real one: it would replace the calculator's own programs.**

<details>
<summary><b>Build</b></summary>

`bash source/build.sh ti89.zip` on Ubuntu 24.04 with gcc-m68k-linux-gnu and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No program of the maker is in it, and the game isn't made or approved by Texas Instruments.

No library is linked in.
