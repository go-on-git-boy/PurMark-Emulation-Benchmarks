# SNES Benchmark, version 4

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download SNES Benchmark.sfc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/snes/SNES%20Benchmark.sfc)** (2 MB, for the Super Nintendo or Super Famicom)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, figures, camera, colors, order and timing, at 60 pictures a second in every scene (version 3: 13 to 30).
It is a cartridge with the **Super FX chip** (GSU-2, 64 KB of work RAM, no battery). An emulator without that chip can't run it.

It plays by itself, needs no button and stays on its result page.
**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below | loudspeakers painted anew 20 times a second and the chain of cats, both enlarged by the Super FX chip, added colors |
| RACE | every car is driven by a smaller car, on a tongue between teeth | a road moved on every line, teeth and stacks of cars enlarged by the Super FX chip |
| CROWD | the microphone tells the jokes, its stand is the comedian | about 130 cats painted anew 20 times a second, a ray of light bent on every line, added colors |
| BATTLE | the band plays at its own funeral, kittens hang on the strings | fire, 4 musicians, 7 hanging cats, beams of light, a floor moved on every line |

There are no words in the scenes, only a bar that shows how far each one is. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- The camera doesn't tilt.
- The eyes on the screens of BATTLE stay still.
- Far figures are drawn anew a few times a second and only moved in between.
- The top 8 lines are dark in the scenes. The console needs that time for sending pictures.

</details>

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED | How long the run took in the console's own time: 42.0 seconds. |
| YOUR SPEED | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 4 has to show `88CE65BD`**. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 4 has new scenes, so its numbers can't be compared with those of older versions.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in Snes9x (x86 and arm64), Snes9x 2010, bsnes, Mesen-S and both SNES cores of Mednafen.
- By calculation an Anbernic RG35XX SP needs 38 to 47 % of one processor core for it, with the usual Snes9x. Version 3 needed 49 to 59 % by the same method.
- **Version 4 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number.
- It is made for 60 pictures a second.
- The console shows at most 32 sprites or 34 tiles in one line. Where many figures meet, a far one can be partly missing.
- Nobody has listened to it yet, and it has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh "SNES Benchmark.sfc"` on Ubuntu 24.04 with `gcc`, `python3`, `python3-numpy` and `python3-pil`.
`LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release of the llvm-mos SDK (used: clang 24.0.0git, commit 5421e27). This gives exactly the file above.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
- **In the file, but not played:** [Meow](https://opengameart.org/content/meow) by IgnasD, [Cat Purr & Meow](https://opengameart.org/content/cat-purr-meow) by Kerzoven, [growl](https://opengameart.org/content/growl) (no name given) and [Group giggling](https://opengameart.org/content/group-giggling) by Nocturnal_Vanguard, all public domain (CC0).

One part by others is linked into it: small helpers of the llvm-mos SDK, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
