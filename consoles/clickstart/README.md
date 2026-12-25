# ClickStart Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ClickStart Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/clickstart/ClickStart%20Benchmark.zip)** (163 KB, for the LeapFrog ClickStart, a cartridge and our own start file)

Unpack the download, but not the zip in it. MAME wants a file with the console's own system program. In its place we made `clikstrt.zip`, which is empty: the console starts the cartridge itself.

**Put it into MAME's rom folder only if you have no `clikstrt.zip` there, and don't replace a real one with it.** MAME warns about a wrong check sum and starts it all the same.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, one freely moved line of the picture for every line of the screen, clouds in front, 37 ships and saucers, 22 flakes |
| RACE | a road with bends, every line new, 14 cars and 45 trees in six sizes, sorted by distance |
| CROWD | 40 figures that jump and push each other, 20 crystals, four parts of the picture at different speeds, grass in front, water in waves |
| BATTLE | a maze, 80 rays and as many textured slices of wall in 34 heights, 40 robots, 80 sparks |
| Sound | two tunes of own notes for four of the console's voices (two leads, bass, noise for drums and hits) |

This is a sibling of our [V.Smile Benchmark](../v-smile/). The ClickStart shows only 64 moving things at once instead of 256, so there are fewer figures here. When more than 35 robots and sparks are in sight in BATTLE, the farthest are left out of the picture, but not out of the calculation. The limit of 64 is taken from MAME.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4220 / your measured seconds, in per cent. 42.2 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 in all four scenes. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `34269388`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame clikstrt -cart "ClickStart Benchmark.bin"
```

It has not been run on a handheld or on a real console, which may be slower: MAME counts the processor's time only roughly. MAME is too heavy for most handhelds. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=clikstrt.zip bash source/build.sh cs "ClickStart Benchmark.bin"` on Ubuntu 24.04 with gcc, python3, Pillow, numpy and pycparser. This gives exactly the two files in the download. The translator from C to the console's processor (`unspcc.py`) is our own.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by LeapFrog.

No library is linked in.
