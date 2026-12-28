# Odyssey 2 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Odyssey 2 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/odyssey2/Odyssey%202%20Benchmark.bin)** (12 KB, for the Magnavox Odyssey 2 / Philips Videopac)

PurMark on a very small console: the [Dreamcast version](../dreamcast/)'s order, places and timing, **drawn very simply** with the console's built-in shapes, 8x8 figures and lines.

It plays by itself, needs no button, and stays on its result page.

**The emulator needs `o2rom.bin`, a copyrighted start program of the console, in the system folder. It is not in this download.** We ran the game only with a small start program of our own (`source/mkstart.py`). **It is untested with the original.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens |
|---|---|
| FLIGHT | a cat falls upward out of its own mouth |
| RACE | every car is driven by a smaller car, on a tongue |
| CROWD | the microphone tells the jokes, the comedian is its stand |
| BATTLE | the band plays at its own funeral, cats hang on the strings |

New pictures of the game a second: 30, 20, 30 and 30.

<details>
<summary><b>What was left out, and why</b></summary>

- No backgrounds, road, curtain, loudspeakers or stage, and no 3D. FLIGHT's chain is four cat heads with sparks.
- The console has too few letters for all of the title and the result page.
- The sound is one voice with few pitches, so the music is only roughly followed.

</details>

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS:** the slowest second of each scene in the console's own time, **not the speed of the emulator**. They should be 30, 20, 30 and 30.
- **Check number:** made from everything that moves. **Version 3 has to show `31336CB1`**, and "right". It is the same number as in version 2 because the program's logic is the same, but **results of the two versions can't be compared**: more and other things are drawn.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on a computer gave the right number in O2EM 1.18 (x86 and arm64), with our own start program.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode, with the right check number. The player reported no slowdown. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number.
- It has not been run on a real console. Nobody has listened to it yet.

<details>
<summary><b>Build</b></summary>

`cd source && bash build.sh out.bin` on Ubuntu 24.04 with python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The figures and program were made for this game, and the notes follow "RIFFAGE" by go-on-git-boy. No start program or logo of the console's maker is in it, and the game isn't made or approved by the makers of the Odyssey 2.

No library is linked in. The compiler and assembler in `source` were made for these games too.
