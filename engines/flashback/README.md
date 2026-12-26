# Flashback Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Flashback Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/flashback/Flashback%20Engine%20Benchmark.zip)** (479 KB, for the engine REminiscence)

Unpack it and open `LEVEL1.MAP` in the folder `Flashback Engine Benchmark`. Keep all files of the folder together and don't rename them.

**It needs no file of Flashback, and nothing of Flashback is in it.** The files only have the names that the engine asks for, so don't put them into the folder of the real game.

It plays by itself, needs no button, and stays on its result page. Don't press Y: it skips a film. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

More trees, houses, clouds, rings, saucers, cars, figures, robots and blasts.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a turning landscape with fields, a river, trees, houses, rings and saucers; about 2,000 forms a picture |
| RACE | a road with bends, 16 cars, trees, lamps, houses |
| CROWD | 156 marching figures and beasts; several thousand forms a picture |
| BATTLE | a flight through a hall with robots, saucers, shots, blasts |

This engine plays films that it draws from filled shapes. The run is made of such films, 140 pictures for each scene, and no level is played, so the figures and collisions
of a real game aren't tested.

**This one is very light.** It shows that the emulator works, not how fast the handheld is.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **560 PICTURES SHOWN** is part of the film and always the same.
- It has **no check number**, because a film can't work anything out.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of REminiscence 0.3.6 on a computer went as it should. The official arm64 core showed the same pictures, on a computer.

We estimate the load on one core of an Anbernic RG35XX SP: FLIGHT 3 %, RACE 2 %, CROWD 7 %, BATTLE 2 %. That is a calculation, not a measurement.

It ran on one handheld, an Anbernic RG35XX SP with our own system, and reached its result page at full speed, about 42 seconds, in REminiscence. It shows no check number. Nobody has listened to it there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUT` on Ubuntu 24.04 with python3 and numpy (2.5.3). This gives exactly the files in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The films, colours, letters and music were all made for this game. It isn't made or approved by the owners of Flashback.

No library is in the files.
