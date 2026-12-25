# MC-10 and Alice Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download MC-10 Benchmark.c10](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/mc10/MC-10%20Benchmark.c10)** (9 KB, a tape file for a TRS-80 MC-10 or the first, red Matra Alice, with the 16 KB extension)

**The emulator needs the computer's own system file (mc10.rom, or alice.rom for the Alice), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is **42.5 seconds**, counted in the emulated pictures of MAME 0.289.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, three clouds |
| RACE | a bending road drawn line by line, hills, four cars and your own |
| CROWD | 12 figures that run, jump and push on two floors |
| BATTLE | a maze, a ray for each of 32 columns, five robots |

Sound: a short note after every picture. Each scene always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **Loading from tape is untested.** For our runs the program was read out of the tape file and put into the memory. With the real system file, type `CLOADM`, start the tape, and then type `EXEC`.
- For the Alice write `alice` instead of `mc10`. It ran there too, with the same number.
- It doesn't run on the Alice 32 and Alice 90, which have another picture chip.
- The picture is made of 64 by 44 blocks. It is the smaller game that we also made for the ZX81.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | The game was planned for 42 seconds, but the emulated computer needs 42.5. **So divide 42500 by your measured seconds instead**: 1000 is full speed. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.8, 3.0, 3.3 and 3.5. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `0D5C9C57`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. It showed the same number in MAME 0.289. Start it with:

```sh
mame mc10 -ramsize 20K -cassette "MC-10 Benchmark.c10"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 45.0 seconds from the first scene to the result page, full speed is 42.5. That is 94 % speed, with at most 28 % of one processor core, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "MC-10 Benchmark.c10"` with python3, the C compiler [CC6303](https://github.com/zu2/CC6303) in `/opt/cc68`, and the assembler and linker of the [Fuzix-Bintools](https://github.com/EtchedPixels/Fuzix-Bintools) in `/opt/fcc`. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Tandy or Matra.

Parts by others that are linked into it:

- the small counting routines of the C compiler [CC6303](https://github.com/zu2/CC6303), under the license of cc65: free for any use, without warranty
