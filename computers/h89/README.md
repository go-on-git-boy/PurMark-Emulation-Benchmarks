# Heathkit H89 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Heathkit H89 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/h89/Heathkit%20H89%20Benchmark.bin)** (9 KB, a program for a Heathkit H89 or Zenith Z-89 with 16 KB)

**The emulator needs the computer's own system file (2732_444-142_mtr90.u518, 2716_444-19_h17.u520, and four files of the terminal in it), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 1.5, 1.2, 1.7 and 0.9. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `FA02C187`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

Sound: only the bell of the terminal at the beginning of each scene. **The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

Full runs in MAME 0.264 on two computers gave the right number. It has not been run in newer versions. Start it with:

```sh
mame h89 -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

It runs in MAME. We haven't tried it on a handheld yet.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Heathkit.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
