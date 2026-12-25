# Cave Story Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Cave Story Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/cavestory/Cave%20Story%20Engine%20Benchmark.zip)** (324 KB, for the engine NXEngine)

Unpack it and open `Doukutsu.exe` in the folder `Cave Story Engine Benchmark`. Keep all files of the folder together and don't rename them.

**`Doukutsu.exe` is not a program**, and Windows can't run it. The engine looks for a file of this name to take music, sounds and the list of maps out of it, and ours holds only our own.

**It needs no file of Cave Story, and nothing of Cave Story is in it.** The files only have the names that the engine asks for, and those the run doesn't use are nearly empty. Don't put
them into the folder of the real game.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

More saucers, ships, clouds, cars, figures, birds, balls of fire and explosions.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | five layers of land at different speeds, clouds in four sizes, 86 saucers, three groups of small ships |
| RACE | a town at night in five layers, 60 cars with exhaust smoke, clouds |
| CROWD | a map 1,664 dots wide that slides past, about 2,000 walking figures, beasts and birds; the figures and beasts run into walls and fall off ledges |
| BATTLE | the great machine of the engine's "Core" fight with five guards that shoot, waves of ships, fire balls with trails, explosions |

Each scene has 630 steps, 60 a second.

- **Press nothing during the run.** Any button makes the engine leave the run for its own menu, which then says RUN STOPPED. Reset the game to run it again.
- After a reset, ships and birds take other ways than after a fresh start, with much the same amount of work. **For exactly the same run, close the game and open it again.**
- The engine writes a file `settings.dat` into the folder. That is its own file for its settings.

**This one is light.** It shows more that the emulator works than how fast the handheld is.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- The page says that the run is over and how to work out the speed. It has **no check number** and counts no pictures, because the scripts of this engine can't calculate.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of NXEngine 1.0.0.6 on a computer went as it should. The official arm64 core showed the same pictures, on a computer.

We estimate the load on one core of an Anbernic RG35XX SP: FLIGHT 20 %, RACE 17 %, CROWD 23 %, BATTLE 21 %. That is a calculation, not a measurement.

It has not been run on a handheld yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUT` on Ubuntu 24.04 with python3 and numpy (2.5.3). This gives exactly the files in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, maps, scripts, letters, music and sounds were all made for this game. It isn't made or approved by the owners of Cave Story or the makers of NXEngine.

No library is in the files. `source/names.py` lists the file names that NXEngine asks for, and the places in the pictures where it cuts out its figures.
