# Basic Master Jr Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Basic Master Jr Benchmark.mot](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/bmjr/Basic%20Master%20Jr%20Benchmark.mot)** (23 KB, a program for a Hitachi Basic Master Jr. (MB-6885) with 64 KB)

**The emulator needs the computer's own system file (bas.rom, mon.rom, prt.rom and font.rom), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 1.6, 1.6, 2.0 and 2.0. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `FC2BD418`** and "as it should be". Another number means that the emulator calculated something differently. |

**Did you download this game before December 25, 2026?** Take the new file. The old one needed about 46 seconds at full speed because of slow pauses between the scenes, so it scored only about 920. The scenes and the check number are the same.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. In the older MAME 0.264 the screen stayed black. Start it with:

```sh
mame bmjr -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.0 seconds from the first scene to the result page, full speed is 42, with 31 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Hitachi.

Parts by others that are linked into it:

- the small counting routines of the C compiler [CC6303](https://github.com/zu2/CC6303), under the license of cc65: free for any use, without warranty
