# Fujitsu FM-7 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Fujitsu FM-7 Benchmark.d77](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/fm7/Fujitsu%20FM-7%20Benchmark.d77)** (341 KB, a disk for a Fujitsu FM-7 or NEW7)

**The emulator needs the computer's own system file (`boot_dos_a.rom`, `subsys_c.rom` and `fbasic300.rom`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, six craft that turn, clouds |
| RACE | a bending road, hills, cars and trees in four sizes |
| CROWD | 48 figures that run, jump and push on floors |
| BATTLE | a maze, a ray for each strip of the picture, robots and their shots |

Sound: two voices, a bass and noise of the sound chip. Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- The disk starts itself. On the real computer set the switch for the start to DOS.
- The computer has two processors, and the second one has the picture memory. The game gives the second one its program with a known test command of the maker's system file. With the real file that is untested.
- On the real computer the second processor sometimes has to wait for the picture. MAME leaves that out, and the steps have no reserve for it.
- It is untested on an FM-77AV.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 3.5, 3.3, 3.8 and 3.1. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `CF1CC222`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame fm7 -flop1 "Fujitsu FM-7 Benchmark.d77"
```

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Fujitsu FM-7 Benchmark.d77"` on Ubuntu 24.04 with gcc, python3, python3-pil, pycparser from pip and 6809tools (CMOC 0.1.67 and lwtools, https://github.com/8bitworkshop/6809tools, commit 1ff9f4c). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Fujitsu.

No library is linked in.
