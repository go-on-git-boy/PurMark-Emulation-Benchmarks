# Channel F Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Channel F Benchmark.chf](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/channelf/Channel%20F%20Benchmark.chf)** (15 KB, for the Fairchild Channel F)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

No system file is needed: the emulator has its own replacement built in, and the game ran with that. It is untested with the original start programs.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | about 19 | ships and saucers over moving lines |
| RACE | about 20 | cars that come towards you |
| CROWD | about 24 | figures that run and jump over rows of waving ones |
| BATTLE | about 24 | a maze from above with robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

The console has only one picture memory, so a figure can be seen half drawn.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- It shows no pictures a second, because the console has no clock that a game could read.
- **Check number:** made from everything that moves. **Version 1 has to show `A0B105AA`**, and "right". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: FreeChaF 1.0.

On one handheld, an Anbernic RG35XX SP with our own system, it ran at full speed with the right check number: 42.2 seconds instead of 42 in FreeChaF, with at most 7 % of one processor core.

It has not been run on a real console yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Channel F Benchmark.chf"` on Ubuntu 24.04 with python3 and Python's own library. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the makers of the Channel F.

No library is linked in. The compiler and assembler in `source` were made for these games too.
