# Cave Story Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Cave Story Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/cavestory/Cave%20Story%20Engine%20Benchmark.zip)** (324 KB, for the engine NXEngine)

Unpack it and open `Doukutsu.exe` in the folder `Cave Story Engine Benchmark`. Keep all files of the folder together and don't rename them.

**`Doukutsu.exe` is not a program**, and Windows can't run it. The engine looks for a file of this name to take music, sounds and the list of maps out of it, and ours holds only our own.

**It needs no file of Cave Story, and nothing of Cave Story is in it.** The files only have the names that the engine asks for, and those the run doesn't use are nearly empty. Don't put them into the folder of the real game.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- The page says that the run is over and how to work out the speed. It has **no check number** and counts no pictures, because the scripts of this engine can't calculate.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of NXEngine 1.0.0.6 on a computer went as it should. The official arm64 core showed the same pictures, on a computer.

It has not been run on a handheld yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, maps, scripts, letters, music and sounds were all made for this game. It isn't made or approved by the owners of Cave Story or the makers of NXEngine.

No library is in the files. `source/names.py` lists the file names that NXEngine asks for, and the places in the pictures where it cuts out its figures.
