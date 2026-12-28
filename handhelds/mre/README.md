# MRE Phone Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download mre-phone-benchmark.vxp](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/mre/mre-phone-benchmark.vxp)** (89 KB, for simple phones with MediaTek's system MRE, such as Nokia's Series 30+, in the emulator VxpEmu)

**For emulators only.** The program has no signature, and most phones want one.

Open it in [VxpEmu](https://github.com/AloysHF/VxpEmu), or in RetroArch with the VxpEmu core. No system file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in the worst second of each scene. Full speed shows 16 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `796307DA`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

A slow device takes longer for a run.

## Where it runs

Full runs on two computers gave the right number in the RetroArch core of VxpEmu, built from its source, at full speed.

It has not been run on a handheld or on a real phone.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by MediaTek.

No library is linked in.
