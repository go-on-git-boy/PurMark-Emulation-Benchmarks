# ClickStart Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ClickStart Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/clickstart/ClickStart%20Benchmark.zip)** (163 KB, for the LeapFrog ClickStart, a cartridge and our own start file)

Unpack the download, but not the zip in it. MAME wants a file with the console's own system program. In its place we made `clikstrt.zip`, which is empty: the console starts the cartridge itself.

**Put it into MAME's rom folder only if you have no `clikstrt.zip` there, and don't replace a real one with it.** MAME warns about a wrong check sum and starts it all the same.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4220 / your measured seconds, in per cent. 42.2 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 in all four scenes. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `34269388`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame clikstrt -cart "ClickStart Benchmark.bin"
```

It has not been run on a handheld or on a real console, which may be slower: MAME counts the processor's time only roughly. MAME is too heavy for most handhelds.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by LeapFrog.

No library is linked in.
