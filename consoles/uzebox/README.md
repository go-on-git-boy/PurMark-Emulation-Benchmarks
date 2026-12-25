# Uzebox Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Uzebox Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/uzebox/Uzebox%20Benchmark.zip)** (14 KB, for the Uzebox)

Unpack it and copy `Uzebox Benchmark.uze` to your Uzebox games.

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

No system file is needed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 20 | a ground of stripes that comes nearer, saucers and ships |
| RACE | 12 | a road that bends, bent line by line, cars, striped land, trees |
| CROWD | 15 | figures that run, jump and push each other on several floors |
| BATTLE | 15 | a maze, one ray for each strip of the picture, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

It draws straight into the picture that is shown, so pictures can tear.

**The emulator is heavy.** We estimate that Uzem is too slow for full speed on an Anbernic RG35XX SP, with every Uzebox game. That is not a measurement. Our [faster Uzem core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/uzebox-uzem) needs 34 % of one processor core by calculation, and took up to 47 % when we measured it there.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above (the lowest are rounded). Less means that the emulated console itself couldn't keep up.
- **Check number:** made from everything that moves. **Version 1 has to show `F5B428C4`**, and "as it should be". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: Uzem 2.0.

It ran on one handheld, an Anbernic RG35XX SP with our own system, in our [faster core](https://github.com/go-on-git-boy/h700-core-pack): 42.7 seconds instead of 42.0, with at most 47 % of one processor core, and the right check number. It has not been run on a real console yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Uzebox Benchmark.uze"` on Ubuntu 24.04 with gcc-avr (7.3.0), avr-libc (2.0.0) and python3. This gives exactly the file in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the makers of the Uzebox.

Two parts by others are linked into it, small helpers of the compiler: libgcc (GPL 3 with the [GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html))
and the start code of avr-libc ([BSD license](avr-libc-LICENSE.txt)). No part of the Uzebox kernel is used.
