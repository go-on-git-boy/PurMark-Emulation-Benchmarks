# Playdia Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Playdia Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/playdia/Playdia%20Benchmark.zip)** (6.8 MB, for Bandai's Playdia)

Unpack it and open `Playdia Benchmark.cue`. Keep both files together and don't rename them.

**This one is a video disc and not a program.** The discs of this console are films with places to jump to, and its emulator plays nothing else. So the disc shows the four scenes
of our [PlayStation Benchmark](../ps1/) (version 3) as a film in the console's own format, with sound. No system file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | film of the first scene of our PlayStation Benchmark |
| RACE | film of the second one |
| CROWD | film of the third one |
| BATTLE | film of the fourth one |

Together that is 630 pictures, 15 a second, each as large as the speed of the disc allows. Fine patterns look a little coarse.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- It has **no check number** and counts no pictures, because a film can't work anything out.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of PlaydiaEmu on a computer went as it should. It is the only emulator of this console that we know of.

Whether a real console plays this disc isn't known. The film format was found out by the emulator's author.

Version 1 ran on an Anbernic RG35XX SP with our own system: about 42 seconds from the first scene to the result page, as it should be, with at most 12 % of one processor core, in the core PlaydiaEmu. It has not been run on a real console. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh PCSX-REARMED-CORE "PlayStation Benchmark.cue" "Playdia Benchmark.cue"` on Ubuntu 24.04 with gcc 13, python3, numpy, Pillow 13.0.0, the PCSX ReARMed
core of RetroArch for computers (December 2026) and version 3 of our PlayStation Benchmark. This gives exactly the files in the download. Another version of the core
can give a slightly different film.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
Everything on the disc was made for our benchmarks. The disc isn't made or approved by Bandai.

No library is on the disc.
