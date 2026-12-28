# Atari ST Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari ST Benchmark.st](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/atarist/Atari%20ST%20Benchmark.st)** (720 KB, for an Atari ST with a colour screen, 50 pictures a second)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Starting the computer comes before that.

No system file is needed in **hatariB**: it has the free system EmuTOS built in, and the game ran with that. The older core named Hatari wants a copyrighted `tos.img`. The game is untested there.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 3, 5, 4, 5. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `09247FAD`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: hatariB 1.1 (commit 793b4e0).

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.4 seconds from the first scene to the result page, full speed is 42, with at most 57 % of one processor core, in the core hatariB, with the free EmuTOS. In NextUI's player it needs "Core Sync" on Native, else it runs too fast (36.1 seconds).

It has not been run on a real computer yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by Atari.

No library is linked in.
