# SWTPC 6800 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download SWTPC 6800 Benchmark.s19](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/swtpc/SWTPC%206800%20Benchmark.s19)** (26 KB, a program in Motorola S records for a SWTPC 6800 with 32 KB and a serial card in place 1)

**The emulator needs the computer's own system file (swtbug.bin), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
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

Sound: only the bell of the terminal. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **The start line needs a small script of ours:** [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/swtpc/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. It puts the game into the memory and starts it.
- **The picture goes in letters over a serial line to a terminal** of 80 by 24 letters, at 9600 bits a second. The line is also the clock, so the run is faster or slower at another speed.
- The terminal has to know a few control signs, which are in the source. MAME's own terminal does. On one that doesn't, the picture is a mess, but the check number stays right.
- **Loading the file over the terminal is untested.** On the real computer type `L`, send the file as text, then start address 0100 (hex).
- The picture is made of 64 by 48 blocks. It is the smaller game that we also made for the ZX81.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.0, 1.7, 2.1 and 1.2. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `FFCDF0EA`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number. Start it with:

```sh
mame swtpc -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: about 42 seconds from the first scene to the result page, full speed is 42, with 98 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "SWTPC 6800 Benchmark.s19"` with python3, the C compiler [CC6303](https://github.com/zu2/CC6303) in `/opt/cc68`, and the assembler and linker of the [Fuzix-Bintools](https://github.com/EtchedPixels/Fuzix-Bintools) in `/opt/fcc`. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by the makers of the SWTPC 6800.

Parts by others that are linked into it:

- the small counting routines of the C compiler [CC6303](https://github.com/zu2/CC6303), under the license of cc65: free for any use, without warranty
