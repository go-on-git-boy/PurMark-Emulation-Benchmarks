# V.Smile Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download V.Smile Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/v-smile/V.Smile%20Benchmark.zip)** (3084 KB, a cartridge for the VTech V.Smile, with empty stand-ins for the console's own files)

Unpack it. MAME wants the console's own start program, which is copyrighted and not in this download. It isn't needed: `vsmile.zip` takes its place and holds only empty files.

**Put it into MAME's rom folder only if you have no `vsmile.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button and stays on its result page. A run takes about 46 seconds at full speed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds. 30 pictures a second is full speed. SAME RUN CHECK has to be **22DCF01F**. Results of different versions can't be compared.

![The title page, the four scenes and the result page](pictures.png)

## Where it runs

Full runs on a computer gave the right number in [veesem](https://github.com/sp1187/veesem) (with our own RetroArch part) and MAME 0.264. **Version 2 has not been run on a handheld or on a real V.Smile.** Start it in MAME with:

```sh
mame vsmile -cart "V.Smile Benchmark.bin"
```

[Version 1](version-1/) is still here.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The license of the music is in the zip. No logo or program of the maker was copied, and the game isn't made or approved by VTech.

No library is linked in.
