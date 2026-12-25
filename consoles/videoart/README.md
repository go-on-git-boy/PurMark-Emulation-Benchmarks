# VideoArt Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download VideoArt Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/videoart/VideoArt%20Benchmark.zip)** (8 KB, for the LJN VideoArt (1987), a cartridge and our own start file)

**This benchmark measures emulators only. The cartridge does nothing in a real VideoArt.** A cartridge of this console can hold only pictures, the program is always inside the console. So our program sits in the start file `videoart.zip`, in the place of the console's own.

Unpack the download, but not the zip in it. Put `videoart.zip` into MAME's rom folder **only if you have no `videoart.zip` there, and don't replace a real one with it:** real cartridges need that one. MAME warns about wrong check sums and starts it all the same.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | Hills and mountains that move at two speeds, redrawn line by line where they change, a ship, birds, saucers, shots and clouds |
| RACE | A road with bends, both edges of 120 rows moved one by one, three cars, bushes and posts in seven sizes, middle line, own car |
| CROWD | Ten rows with 210 people, five rows take a step at a time, 210 pictures drawn in every step |
| BATTLE | A town seen from inside, 32 rays, walls in four colours, a robot that comes and goes |
| Sound | None, the console has none |

The console has no sound. It has only one memory for the picture, so you can see how things are drawn. That belongs to the console, not to the emulator.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| FPS | Pictures a second in the console's own time, **not the speed of the emulator**. Full speed shows 12.0, 10.8, 12.0 and 11.3. |
| CHECK | A number made from everything that moves. **Version 1 has to show `79E6A168`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame videoart -cart "VideoArt Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.8 seconds from the first scene to the result page, full speed is 42, with at most 100 % of one processor core, in the core MAME. **It only started in two of three tries there**, else the screen stayed black. A second whole run took 43.3 seconds, with at most 79 %. It has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`BOOT=videoart.zip bash source/build.sh "VideoArt Benchmark.bin"` with python3 alone. This gives exactly the two files in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by LJN.

No library is linked in.
