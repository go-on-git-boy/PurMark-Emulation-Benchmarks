# 3DO Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download 3DO Benchmark.iso](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/3do/3DO%20Benchmark.iso)** (800 KB, for the 3DO)

**It needs a current version of the emulator Opera, from December 2026 or newer** (commit ad9d717 was tested). Opera then starts the disc with
its own free start program, Opera Boot. No BIOS file is needed.

It plays by itself, needs no button, and stays on its result page. Opera Boot shows its own page for about 8 seconds first. Then a run takes
**46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What is in it |
|---|---|---|
| FLIGHT | 15 | nine ships over hills, fields and a river, about 100 trees, haze |
| RACE | 15 | 14 cars on a hilly course with a road, trees, houses, arches, dust |
| CROWD | 15 | 18 figures with moving parts that run, jump and push each other on a square, 14 crystals, 8 pillars, shadows |
| BATTLE | 15 | a large robot and eight small ones between 16 houses, up to 72 shots, explosions and smoke |

Each scene lasts 10.5 seconds at full speed and always has the same 150 steps, whatever the speed.

The processor plays the game, the matrix unit turns the corners, the cel engine draws every surface as a textured cel with light, haze, holes or
see-through, and the sound chip runs a program of its own with nine voices and a filter. The disc drive isn't used after the start.

**This one is heavy.** We expect the unchanged emulator to reach about two thirds of full speed on an Anbernic RG35XX SP. That is an estimate,
not a measurement.

A robot, car or figure right in front of the camera can miss a side. That is a fault of the game and not of the emulator.

## The result page

| Name | Meaning |
|---|---|
| FIRST SCENE TO HERE 42.0 SECONDS IF FAST | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 15 everywhere. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves and from the last picture of each scene. **Version 1 has to show `3AF2397F`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Full runs were made on computers in RetroArch's official Opera cores for x86 and arm64 (commit ad9d717, December 2026) and gave the right check number.
- Leave the core on its default settings. High resolution, a faster processor or a faster cel engine change the work, and maybe the number.
- Older versions of Opera need the console's BIOS. The game is untested there.
- Run on one handheld, an Anbernic RG35XX SP, with a sped-up build of Opera, which is in our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack): 99 % speed, and the right check number.
- It has not been run on a real console yet. The disc isn't signed, so a normal console won't start it.
- It is made for 60 pictures a second (America, Japan). Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "3DO Benchmark.iso"` on Ubuntu 24.04 with python3, numpy, Pillow and curl. This gives exactly the file above. The console's
processor is too old for today's compilers, so `source/tools.sh` fetches GCC 6.3.1 and binutils 2.27 (GPL) and the library isl 0.17.1 (MIT)
into a folder of its own. Nothing of them is in the game.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
Everything was made for this game. No libraries are used. The disc holds nothing of the console's operating system or start program, and the game
isn't made or approved by the makers of the 3DO.

How the chips work was learned from the source of Opera, which goes back to FreeDO, and from the description of the start program in Opera Boot.
No code was copied. FreeDO asks for its authors to be named: Alexander Troosh, Maxim Grishin, Allen Wright, John Sammons, Felix Lazarev.
