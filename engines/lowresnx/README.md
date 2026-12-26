# LowRes NX Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download LowRes NX Engine Benchmark.nx](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/lowresnx/LowRes%20NX%20Engine%20Benchmark.nx)** (47 KB, a program for LowRes NX)

No other file is needed. The emulator shows its own start picture for about 3 seconds first.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

Every scene is worked out anew for every picture (60 a second) instead of every second one, and 16 shots instead of 8 in FLIGHT.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | sea and islands in perspective, line by line, 48 ships and trees, shots, blasts |
| RACE | a road with bends, line by line, 12 cars, 40 trees |
| CROWD | 56 figures, beasts and robots on a tiled square, 8 shots |
| BATTLE | a maze worked out ray by ray, 16 robots, shots, blasts |

The game is written in BASIC. Each scene lasts 10.5 seconds at full speed. The simulated machine allows only a fixed amount of work for each picture, and
the game stays inside it.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **CHECK:** made from everything that moves. **Version 2 has to show `4C432BD8`**, and "as it should be". Another number means that the engine calculated something
  differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of LowRes NX 1.2 on a computer gave the right number. The official arm64 core did so too, on a computer.

We estimate the load on one core of an Anbernic RG35XX SP: FLIGHT 25 %, RACE 25 %, CROWD 22 %, BATTLE 26 %. That is a calculation, not a measurement.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.6 seconds from the first scene to the result page, full speed is 42, in LowRes NX. Nobody has listened to it there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "LowRes NX Engine Benchmark.nx"` on Ubuntu 24.04 with python3 and numpy (2.5.3). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the maker of LowRes NX.

No library is in the file.
