# 3DO Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download 3DO Benchmark.iso](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/3do/version-1/3DO%20Benchmark.iso)** (800 KB, for the 3DO)

**It needs a current version of the emulator Opera, from December 2026 or newer** (commit ad9d717 was tested). Opera then starts the disc with its own free start program, Opera Boot. No BIOS file is needed.

It plays by itself, needs no button, and stays on its result page. Opera Boot shows its own page for about 8 seconds first. Then a run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FIRST SCENE TO HERE 42.0 SECONDS IF FAST | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 15 everywhere. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves and from the last picture of each scene. **Version 1 has to show `3AF2397F`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Full runs were made on computers in RetroArch's official Opera cores for x86 and arm64 (commit ad9d717, December 2026) and gave the right check number.
- Leave the core on its default settings. High resolution, a faster processor or a faster cel engine change the work, and maybe the number.
- Older versions of Opera need the console's BIOS. The game is untested there.
- Run on one handheld, an Anbernic RG35XX SP, with a sped-up build of Opera, which is in our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack): 99 % speed, and the right check number.
- It has not been run on a real console yet. The disc isn't signed, so a normal console won't start it.
- It is made for 60 pictures a second (America, Japan).

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
Everything was made for this game. No libraries are used. The disc holds nothing of the console's operating system or start program, and the game
isn't made or approved by the makers of the 3DO.

How the chips work was learned from the source of Opera, which goes back to FreeDO, and from the description of the start program in Opera Boot.
No code was copied. FreeDO asks for its authors to be named: Alexander Troosh, Maxim Grishin, Allen Wright, John Sammons, Felix Lazarev.
