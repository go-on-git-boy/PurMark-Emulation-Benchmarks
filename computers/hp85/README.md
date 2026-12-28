# HP-85 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download HP-85 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/hp85/HP-85%20Benchmark.zip)** (5 KB, a plug-in ROM of 8 KB for an HP-85 with 16 KB)

**The emulator needs the computer's own system file (romsys1.bin and five more), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| Numbers beside the scenes | Pictures a second in the computer's own time, **not the speed of the emulator**. Full speed shows 3.0, 3.1, 2.5 and 3.0. |
| OK, with a number | A number made from everything that moves. **Version 1 has to show `8F5FFA80`** and "OK". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame hp85 -rom1 hp85bench -hashpath FOLDER/hash -rompath "FOLDER;YOUR SYSTEM FILES"
```

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 43.0 seconds from the first scene to the result page, full speed is 42, in MAME.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Hewlett-Packard.

No library is linked in.
