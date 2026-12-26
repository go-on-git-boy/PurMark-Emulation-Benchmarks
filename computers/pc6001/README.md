# PC-6001 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NEC PC-6001 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pc6001/NEC%20PC-6001%20Benchmark.bin)** (16 KB, a cartridge for a NEC PC-6001 with 32 KB)

**The emulator needs the computer's own system file (`basicrom.60`, `cgrom60.60` and `upd8049.ic17`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 70 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is **64.6 seconds**, counted in the emulated pictures of MAME 0.289.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, five clouds |
| RACE | a bending road, hills, three cars and three trees in four sizes |
| CROWD | 24 figures that run, jump and push on three floors |
| BATTLE | a maze, a ray for each strip of the picture, eight robots and their shots |

Sound: two voices, a bass and noise of the sound chip. Each scene always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- An unextended PC-6001 has 16 KB, too little for the game. The PC-6001mkII and later models are untested.
- In the real computer the picture chip takes time away from the processor. MAME leaves that out, so a real one or a more exact emulator can need longer than 42 seconds.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | The game was planned for 42 seconds, but the emulated computer needs 64.6. **So divide 64600 by your measured seconds instead**: 1000 is full speed. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 6.2, 4.5, 4.5 and 2.6. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `7A30165F`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame pc6001 -cart1 "NEC PC-6001 Benchmark.bin"
```

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 65.6 seconds from the first scene to the result page, full speed is 64.6, in MAME (this computer itself needs 64.6 seconds). Nobody has listened to it there.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "NEC PC-6001 Benchmark.bin"` on Ubuntu 24.04 with the packages sdcc, gcc, python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by NEC.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
