# Altair 8800 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Altair 8800 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/altair/Altair%208800%20Benchmark.bin)** (9 KB, a program for a MITS Altair 8800 with 16 KB, a serial card 88-2SIO and a terminal)

**The emulator needs the computer's own system file (turnmon.bin and 88dskrom.bin), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, three clouds |
| RACE | a bending road drawn line by line, hills, four cars and your own |
| CROWD | 12 figures that run, jump and push on two floors |
| BATTLE | a maze, a ray for each of 32 columns, five robots |

Sound: only the bell of the terminal at the beginning of each scene. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **With the real system file, type `J 000000` to start the game.** That is untested: our own start file starts it by itself.
- **The picture goes in letters over a serial line to a terminal** of 80 by 24 letters, at 9600 bits a second. It has to know a few control signs, which are in the source. MAME's own terminal does. On one that doesn't, the picture is a mess, but the check number stays right.
- The file belongs at address 0 and starts there.
- The picture is made of 64 by 48 blocks. It is the smaller game that we also made for the ZX81.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | **Fixed numbers, not measured in your run.** The computer has no clock, so we measured each scene once in MAME: 1.0, 0.9, 1.1 and 1.2 pictures a second. Only your watch shows the speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8DE24F06`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number. Start it with:

```sh
mame al8800bt -quik "Altair 8800 Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 45 to 48 seconds from the first scene to the result page, full speed is 42. That is about 90 % speed, with at most 99 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`Z88DK=FOLDER bash source/build.sh "Altair 8800 Benchmark.bin"` with python3 and z88dk 2.4. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by MITS.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
