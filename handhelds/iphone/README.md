# iPhone Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download iPhone Benchmark.ipa](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/iphone/iPhone%20Benchmark.ipa)** (45 KB, for the first iPhone and iPod touch and later ones up to the iPhone 5, and the emulator touchHLE)

**Don't unpack the download**, it is the whole app. Open it in touchHLE. That program may say that there is no icon, which is true and does no harm.

A real iPhone starts only signed apps, unless it is jailbroken. We haven't tried it on one.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| THE RUN TOOK | Real seconds for the four scenes, 42.0 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `80D6F397`** and "IS RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

When the machine is late, pictures are left out, but at most three in a row, so below 15 pictures a second the run takes longer.

## Where it runs

Several full runs in touchHLE (its development version of December 2026) on a computer gave the right number, at 30 to 41 pictures a second. That computer has no graphics chip, so **we have never seen it at full speed**, and these speeds say nothing about yours.

It has not been run on a real iPhone. We don't know if touchHLE could run on an Anbernic RG35XX SP.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Apple.

No library is linked in, and nothing of Apple's development kit is in it.
