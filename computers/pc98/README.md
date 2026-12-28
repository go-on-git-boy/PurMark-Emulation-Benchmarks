# PC-98 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PC-98 Benchmark.hdm](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pc98/PC-98%20Benchmark.hdm)** (1.3 MB, for an NEC PC-9801 with a 386, 16 colours and a sound card)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Starting the computer comes before that.

No system file is needed: Neko Project II kai has a small replacement built in, and the game ran with that. It is untested with the real files.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 2, 3, 2, 2. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `D463AF13`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Neko Project II kai rev. 22 (commit 1f9d90c).

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.5 seconds from the first scene to the result page, full speed is 42, with at most 32 % of one processor core, in the core Neko Project II kai.

It has not been run on a real computer yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by NEC.

No library is linked in.
