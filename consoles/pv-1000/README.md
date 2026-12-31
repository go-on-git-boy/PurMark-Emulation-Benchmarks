# Casio PV-1000 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Casio PV-1000 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/pv-1000/Casio%20PV-1000%20Benchmark.bin)** (32 KB, a cartridge for the Casio PV-1000)

No BIOS is needed. **It needs a new MAME:** 0.289 works, and 0.264 crashes with every cartridge of this size. Start it with:

```sh
mame pv1000 -cart "Casio PV-1000 Benchmark.bin"
```

It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| LOWEST PICTURES | The fewest new pictures in one second of the console's own time, **not the speed of the emulator**. It should be 14 in every scene. |
| RUN CHECK | A number made from everything that the program read for its pictures and from the picture that stands in the console's memory. **Version 2 has to show `0FD37054`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The scenes are made of squares of 8 by 8 points in the console's 8 colors, up to 223 different ones for each scene. The parts that move get other squares, nearly 15 times a second. The stars, sparks and small cats are drawn point by point into the console's 1 KB of picture memory.

## Where it runs

- Full runs in MAME 0.289 on a computer gave the right number at full speed, with every picture right. No other emulator was tried.
- Version 2 has not been run on a handheld or a real console yet. On slower handhelds MAME may be too heavy.

## Versions

- **2:** the new PurMark show, with music. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, letters, scenes, cats, band and pictures were made for this game. No logo or program of the console's maker is in it, and the game isn't made or approved by Casio.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
