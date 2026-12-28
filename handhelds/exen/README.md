# ExEn Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download exen-benchmark.exn](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/exen/exen-benchmark.exn)** (47 KB, for European phones with the game system ExEn, in the emulator exen-reloaded)

It runs in the emulator [exen-reloaded](https://github.com/zdiemer/exen-reloaded), as a program of its own:

```sh
exen-reloaded exen-benchmark.exn
```

or in RetroArch with the libretro core of the same emulator (not tried in RetroArch itself).

The emulator takes the phone's library from `gensimu.exe`, an old program of In-Fusio that comes with the emulator. Nothing of it is in this benchmark.

**For the emulator only.** It was made from the description that comes with the emulator and never tried on a real phone.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in one real second. Full speed shows 16 in all four scenes. exen-reloaded counts time by a clock of its own, so there it only shows that no picture is left out: use a watch. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `04BDC72A`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

A slow device takes longer for a run.

## Where it runs

Full runs in exen-reloaded 0.2.0 (built from its source on Linux) gave the right number, in its command-line program and in its libretro core. Both share the same inside. No second emulator was found.

It has not been run on a handheld or on a real phone.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by In-Fusio.

No library is linked in.
