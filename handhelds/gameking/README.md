# GameKing Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download GameKing Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gameking/GameKing%20Benchmark.zip)** (248 KB, for the TimeTop GameKing, with our own start file)

Unpack it. The console starts through a file of its own, which is copyrighted and not in this download. In its place we made `gameking.zip`. It does nothing but start our game.

**Put it into MAME's rom folder only if you have no `gameking.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page** ("YOU HAVE BEEN MEASURED"). The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

"YOU HAVE BEEN MEASURED" stays for two and a half seconds, then the numbers come.

| Name | Meaning |
|---|---|
| SPEED % = 4200/SECONDS | **Speed in per cent = 4200 / your measured seconds.** A slow emulator makes your watch show more. |
| The two numbers beside each scene | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 and 60. Less means that the emulated console itself couldn't keep up. |
| The number at the bottom | A check number made from every byte of every picture. **Version 2 has to show `6FFCE76E`** and OK. NO means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in how the emulator shows a right picture.

## Where it runs

A full run on a computer in MAME 0.264 gave the right check number. Start it with:

```sh
mame gameking -cart "GameKing Benchmark.bin"
```

Version 2 has not been run on a handheld or on a real console.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures and letters were made for our games. No logo or program of the console's maker was copied, and the
game isn't made or approved by TimeTop.

Music: RIFFAGE by go-on-git-boy. The farts in CROWD: "Gastric Distress" by LFA, https://opengameart.org/content/gastric-distress, CC0 1.0 (public domain).

No library is linked in.
