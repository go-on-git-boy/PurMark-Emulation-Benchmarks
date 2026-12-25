# Sharp Zaurus Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download zsl5600.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/zaurus/zsl5600.zip)** (34 KB, for the Sharp Zaurus SL-5600, a pocket computer of 2003, in MAME)

**Don't unpack or rename the download.** Put it alone in a folder:

```sh
mame zsl5600 -rompath FOLDER
```

**The file name belongs to another thing.** MAME starts this computer only with a file of this name, so the game takes the place of the computer's own system. Nothing of Sharp's is inside, and no system file is needed. MAME warns about a wrong check sum and says that the machine isn't finished in it. **If you have a real file with this name, keep it, and don't put ours in its place.**

**For emulators only. Don't write it to a real Zaurus,** because it takes the place of the whole start memory.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 40 aircraft over a land with trees and clouds |
| RACE | 30 cars on a street between houses, with lamps |
| CROWD | 30 figures and boxes that push each other |
| BATTLE | 80 balls, 200 sparks, 10 fires and 5 beams of light, one over the other |

The picture has 240 by 320 points and 255 colours. The computer's processor (Intel XScale, 400 MHz) draws the whole 3D picture alone. MAME's window is larger than the screen, so the picture stands at the top left. Every scene always has the same steps. When the machine is late, pictures are left out first, and only after that the run takes longer.

The game works around faults of MAME 0.264 in its sound and its clock. In a version of MAME without them, the music may sound wrong.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| REAL, LOWEST | Pictures a second in the emulated computer's time, and the fewest in one second. In MAME 0.264 it shows 48.3, 40.6, 41.6 and 27.0, lowest 40, 35, 39 and 24. |
| THE RUN TOOK | Seconds in the emulated computer's time, 42.0 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on two computers gave the right number. It is the same number as in our [DoJa Benchmark](../doja/) and [WIPI Benchmark](../wipi/), because the same things move. **MAME needs a very fast computer for it:** ours reached only about a fifth of full speed.

It has not been run on a handheld or on a real Zaurus. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/zaurus/build.sh zsl5600.zip` on Ubuntu 24.04 with gcc-arm-none-eabi, libnewlib-arm-none-eabi and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Sharp.

Parts by others that are linked into it:

- a few small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
