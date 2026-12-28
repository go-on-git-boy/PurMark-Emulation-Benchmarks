# DoJa Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download DoJa Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/doja/DoJa%20Benchmark.zip)** (28 KB, for Japanese i-mode phones with DoJa 4.0 or later, and their emulators)

Unpack it. It holds the game (`.jar`) and its small description (`.jam`). Keep both in one folder. In the emulator openDoJa open the `.jam` file, or:

```sh
java -jar opendoja.jar --run-jam "DoJa Benchmark.jam"
```

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| THE RUN TOOK | Real seconds from FLIGHT to the result page, 42 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

If it is slower than that, the run takes longer.

## Where it runs

Full runs on a computer gave the right number in openDoJa 0.2.6 with Java 25: 59.6 to 60 pictures a second and 42.0 seconds. We built openDoJa without its parts for Flash and 3D hardware, which this game doesn't use.

It has not been run on a real phone, where most would be far too slow for it. An Anbernic RG35XX SP has no emulator for these phones.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for this game. It isn't made or approved by NTT DOCOMO.

No library is in the file.
