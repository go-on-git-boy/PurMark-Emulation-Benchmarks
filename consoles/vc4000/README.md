# Interton VC 4000 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Interton VC 4000 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/vc4000/Interton%20VC%204000%20Benchmark.bin)** (6 KB, a cartridge for the Interton VC 4000 and its relatives)

No system file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 28 saucers and jets that push each other (the four figures used again seven times in each picture), land that slides under them |
| RACE | a road that bends, 6 cars and 6 trees in three sizes |
| CROWD | 36 figures that walk and push each other on nine floors, rows of them jump |
| BATTLE | a maze, one ray for each of 16 columns, 3 robots |
| Sound | the one voice of the console |

The console has four movable figures, a grid of 16 columns, and no letters. All writing is made out of the four figures. The number at the top of the scenes counts steps.

**A real console would need about 44 seconds.** In MAME it makes 53 pictures a second, and the run was timed for that. A real one makes 50.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| FPS | 18, 18, 18 and 8. These numbers are fixed, because the program has no room left to count. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `69F54119`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame vc4000 -cart "Interton VC 4000 Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 41.7 seconds from the first scene to the result page, full speed is 42, with at most 35 % of one processor core, in the core MAME. It has not been run on a real console. On slower handhelds MAME may be too heavy. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Interton VC 4000 Benchmark.bin"` with python3 alone. The compiler and the assembler are our own. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Interton.

No library is linked in.
