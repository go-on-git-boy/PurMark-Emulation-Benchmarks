# Microvision Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Microvision Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/microvision/Microvision%20Benchmark.bin)** (1 KB, a cartridge for the Milton Bradley Microvision (1979), the kind with an Intel 8021 processor)

No start file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | Hills and clouds that scroll by, point by point, a ship that goes up and down |
| RACE | A road with bends, drawn from the bottom to the horizon, middle line, a car that comes nearer, own car |
| CROWD | Twelve people on three floors, every floor walks its own way |
| BATTLE | A town seen from inside, worked out with 16 rays, one side of every house shaded |
| Sound | A tune on the loudspeaker |

The display has 16 by 16 points and forgets everything at once, so the program sends its rows again and again. BATTLE is paler than the other scenes, because it takes most of the processor's time. That belongs to the console, not to the emulator.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| The two rows of 4 digits | A number made from everything that moves. **Version 1 has to show `F749` and `BBFD`**, with a tick below. Another number means that the emulator calculated something differently. The tick checks only a short sum, so read the digits too. |
| FPS | There is no room for them. The program always makes 12.2 steps a second in the console's own time. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame microvsn -cart "Microvision Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, in MAME. The time wasn't measured. **It started one time in two,** otherwise the screen stayed black.

It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Microvision Benchmark.bin"` with python3 alone. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Milton Bradley.

No library is linked in.
