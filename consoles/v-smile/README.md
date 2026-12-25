# V.Smile Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download V.Smile Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/v-smile/V.Smile%20Benchmark.zip)** (250 KB, a cartridge for the VTech V.Smile, with empty stand-ins for the console's own files)

Unpack it. MAME wants the console's own start program, which is copyrighted and not in this download. It isn't needed: `vsmile.zip` takes its place and holds only empty files.

**Put it into MAME's rom folder only if you have no `vsmile.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, one freely moved line of the picture for every line of the screen, clouds in front, 60 ships and saucers, 130 flakes |
| RACE | a road with bends, every line new, 24 cars and 100 trees in six sizes, sorted by distance |
| CROWD | 150 figures that jump and push each other, 40 crystals, four parts of the picture at different speeds, grass in front, water in waves |
| BATTLE | a maze, 80 rays and as many textured slices of wall in 51 heights, 40 robots, 80 sparks |
| Sound | two tunes of own notes for four of the console's voices (two leads, bass, noise for drums and hits) |

The land, the road and the walls lie in the cartridge ready to show, in 32,768 colours. The program works out what goes where.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4220 / your measured seconds. 42.2 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `10290A11`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in MAME 0.289 and in [veesem](https://github.com/sp1187/veesem) with our own RetroArch part. Start it in MAME with:

```sh
mame vsmile -cart "V.Smile Benchmark.bin"
```

**Repaired on 2026-12-25.** The file before used a setting of the picture chip that only MAME knows. In emulators made for the V.Smile alone most cars, robots and letters were missing. The number, the pictures and the length are the same as before, so it is still version 1 and old results stay right.

MAME counts the processor's time only roughly, so a real console may be slower. It has not been run on a handheld or on a real console. MAME is too heavy for most handhelds. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=vsmile.zip bash source/build.sh vsm "V.Smile Benchmark.bin"` on Ubuntu 24.04 with gcc, python3, Pillow, numpy and pycparser. The translator for the console's processor is our own. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by VTech.

No library is linked in.
