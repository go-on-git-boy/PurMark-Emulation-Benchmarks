# Camputers Lynx Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Camputers Lynx 96K Benchmark.tap](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/camplynx/Camputers%20Lynx%2096K%20Benchmark.tap)** (22 KB, a tape file for a Camputers Lynx 96K, the British computer of 1983, not the Atari Lynx)

**The emulator needs the computer's own system file (`lynx9646.ic46`, `lynx9645.ic45` and `lynx9644.ic44`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.8, 3.2, 2.9 and 3.9. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `5CEC84FC`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start `mame lynx96k -cass "Camputers Lynx 96K Benchmark.tap"` and type `MLOAD "BENCH"`. **Loading it from the tape is untested:** our test put the program from the tape file into the memory and started it there.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.9 seconds from the first scene to the result page, full speed is 42, in MAME. An earlier run took 71.6 seconds, we don't know why.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Camputers.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
