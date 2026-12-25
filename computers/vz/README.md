# VTech Laser / VZ Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download VTech Laser Benchmark.vz](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/vz/VTech%20Laser%20Benchmark.vz)** (19 KB, a program for a VTech Laser 310 or VZ300 with the 16 KB memory box, or a Laser 200, 210 or VZ200 with the 64 KB box)

**The emulator needs the computer's own system file (`vtechv20.u12`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, five clouds |
| RACE | a bending road, hills, three cars and three trees in four sizes |
| CROWD | 24 figures that run, jump and push on three floors |
| BATTLE | a maze, a ray for each strip of the picture, eight robots and their shots |

Sound: one voice through the loudspeaker. Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- MAME's Laser makes 62 pictures a second in place of 50. The game notices that and still takes 42 seconds. With 50 pictures a second it is untested.
- The real computer would show specks in the picture, because the game doesn't wait for the pause between two pictures. MAME doesn't show them.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 5.5, 4.1, 4.1 and 2.5. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `335838B3`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame laser310 -mem laser310_16k -dump "VTech Laser Benchmark.vz"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 48.2 seconds from the first scene to the result page, full speed is 42. That is 87 % speed, with at most 49 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "VTech Laser Benchmark.vz"` on Ubuntu 24.04 with the packages sdcc, python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by VTech.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
