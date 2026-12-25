# Pocket PC Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download pocket-pc-benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/pocket-pc/pocket-pc-benchmark.bin)** (52 KB, for the pocket computer in Microsoft's emulator for Windows Mobile (Samsung S3C2410 with an ARM920T), in the emulator CERF)

It runs in the emulator [CERF](https://github.com/gweslab/cerf), which is free for noncommercial use only. Put the file into a folder `devices/bench` beside the program and start:

```sh
cerf.exe --device=bench --board-id=devemu_gen1 --rom-primary=pocket-pc-benchmark.bin
```

No system file is needed. The game takes the place of Windows, and nothing of Microsoft's is inside.

**For emulators only. Don't write it to a real device,** because it takes the place of the whole system.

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

The picture has 240 by 320 points and 65536 colours. The computer's processor draws the whole 3D picture alone. Every scene always has the same steps. When the machine is late, pictures are left out first, and only after that the run takes longer.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| REAL, LOWEST | Pictures in one second, and the fewest in one second. CERF holds the processor back to a set speed. There it shows 24.8, 20.2, 21.4 and 13.3, lowest 19, 17, 20 and 12. |
| THE RUN TOOK | Seconds, 42.0 to 42.2 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in CERF (development version of December 2026) on two computers gave the right number, with the same pictures a second. It is the same number as in our [Zaurus](../zaurus/), [Newton](../newton/), [DoJa](../doja/) and [WIPI](../wipi/) benchmarks, because the same things move.

We ran CERF on Linux with a small front of our own. **Its finished program for Windows was not tried,** so the start line above comes from its description. Microsoft's own emulator was not tried either.

It has not been run on a handheld or on a real Pocket PC. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/pocket-pc/build.sh pocket-pc-benchmark.bin` on Ubuntu 24.04 with gcc-arm-none-eabi, libnewlib-arm-none-eabi and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Microsoft or Samsung.

Parts by others that are linked into it:

- a few small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
