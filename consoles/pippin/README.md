# Pippin Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download pippin.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/pippin/pippin.zip)** (152 KB, a start file for the Apple Bandai Pippin (1996) with a PowerPC processor)

**This benchmark measures emulators only. It can't run on a real Pippin.** MAME has no working disc drive for this console yet, and a real one takes only discs signed by Apple. So our game sits in a start file, in the place of the console's own program. There is no disc.

Don't unpack it. Put `pippin.zip` into MAME's rom folder **only if you have no `pippin.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and that the console isn't working. It starts it all the same.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | A land in perspective, one freely moved line of the picture for every line of the screen, 96 ships and saucers, 140 flakes |
| RACE | A road with bends, every line new, 40 cars and 120 trees in six sizes, sorted by distance |
| CROWD | 180 figures that jump and push each other, 60 crystals, four parts of the picture at different speeds, water in waves |
| BATTLE | A maze, 160 rays and as many textured strips, 48 robots, 120 sparks |
| Sound | Two pulses, a triangle and noise, made by the processor, 22050 a second in stereo, sent by the console's own sound channel |

The processor paints the picture of 320 by 240 points, and it is shown twice as large. The processor also makes the sound: two pulses, a triangle and noise.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4220 / your measured seconds. 42.2 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| CHECK | A number made from everything that moves. **Version 1 has to show `F8948E3E`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. It counts places, not colours. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of MAME (0.289). In RetroArch open `pippin.zip`. In MAME itself this should start it:

```sh
mame pippin
```

MAME 0.264 can't run it. MAME counts the processor's time only roughly, so a real console would be slower.

It has not been run on a handheld. MAME is too heavy for most of them. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh pip pippin.zip` on Ubuntu 24.04 with gcc-powerpc-linux-gnu, python3 and Pillow. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Apple or Bandai.

No library is linked in.
