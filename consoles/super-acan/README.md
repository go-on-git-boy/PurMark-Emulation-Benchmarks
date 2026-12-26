# Super A'can Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Super Acan Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/super-acan/Super%20Acan%20Benchmark.zip)** (33 KB, for the Funtech Super A'can, with our own start file)

Unpack it. The console starts through a small file of its own, which is copyrighted and not in this download. In its place we made `supracan.zip`: 58 bytes that do nothing but start the cartridge. **Put it into MAME's rom folder only if you have
no `supracan.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real files.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land and sky with an own place for every one of the 216 lines, taken by the picture chip out of tables, 52 ships and saucers that push each other, 60 flakes |
| RACE | a road that bends on every line, 28 cars and 70 trees in six sizes |
| CROWD | 100 figures that run, jump and push each other on floors, 24 crystals, water that waves, parts that move at three speeds |
| BATTLE | a maze, one ray for each of 32 columns, 18 robots, 30 sparks |
| Sound | three voices and noise, played by the sound chip out of memory. The console's 6502 is not used |

Sound: three voices and noise. Each scene always has the same steps, whatever the speed.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4220 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30, 30, 30 and 20. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `7B87F23C`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in MAME 0.289 and in Funacan 1.0.3, a small emulator for this console alone. The published Funacan refuses our own start file, so we changed it to accept it; our build of it is in the [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). **In Funacan our benchmark made no sound** on a computer, we don't know why. Start it in MAME with:

```sh
mame supracan -cart "Super Acan Benchmark.bin"
```

**The file was repaired on December 25, 2026.** Funacan showed no backgrounds, because the game left two settings out that MAME doesn't need. The scenes and the SAME RUN CHECK are the same as before, so results of both files can be compared.
MAME 0.264 ran only the first file.

MAME calls its own Super A'can unfinished, and little is known for certain about this console. MAME is too heavy for most handhelds.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42.2, in our build of Funacan, which is in our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). Nobody has listened to it there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh acan "Super Acan Benchmark.bin"` on Ubuntu 24.04 with gcc-m68k-linux-gnu (13), python3 and python3-pil. This gives exactly the file in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, sounds and start file were all made for our benchmark games. It isn't made or approved by Funtech.

No library is linked in.
