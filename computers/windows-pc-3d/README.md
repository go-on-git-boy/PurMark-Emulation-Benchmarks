# PC 3D Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PC3D.EXE](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/windows-pc-3d/PC3D.EXE)** (100 KB, for a PC with a 3D card, in Windows or DOS)

No other file is needed, and nothing is installed. The one file works in two ways, with the same game inside:

- **Windows 95 (OSR2) or later, or Wine:** start it. It draws with OpenGL in a window of 640 by 480.
- **DOS:** it drives a **3dfx Voodoo Graphics** card itself, and a Sound Blaster. It needs a Pentium, HIMEM.SYS without EMM386, and 2 MB of free extended memory. Voodoo 2 and later cards work only in Windows.
- **RetroArch, DOSBox Pure:** open `PC3D.EXE`. The option "3dfx Voodoo Emulation" has to be on, as it is by default. "3dfx Voodoo Performance" chooses if OpenGL or the processor draws.

ESC ends it.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures the speed with the clock of the PC.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Triangles in a picture | What it loads |
|---|---|---|
| FLIGHT | 3,600 to 5,100 | mountains of 64 by 64 squares with fog, see-through water over them, 30 ships, 40 clouds |
| RACE | 5,500 to 7,300 | a bending road over hills, 167 trees with holes, 33 houses, 17 cars, see-through smoke |
| CROWD | 21,000 to 23,500 | 64 figures with joints, their shadows, 20 crystals with glow |
| BATTLE | 400 to 10,000 | a maze whose walls are lit by up to 10 explosions, 60 robots, 150 sparks, much overdrawing |

Each scene has 300 steps, 30 a second, and lasts 10 seconds at full speed. A slower PC takes longer, no step is left out. Pictures of 256 by 256 points with all smaller copies, depth buffer, fog, smoothing, and light by the processor.

## The result page

| Name | Meaning |
|---|---|
| GAME FPS, LOWEST | Pictures a second, 30 at most, and the fewest in one second. |
| COULD DO | Pictures a second without the waiting for the next step. On a fast PC this is the number to look at. |
| SCORE | 10 times the average of COULD DO over the four scenes. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `7FBFD992`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of DOSBox Pure (1.0-preview8), drawn by OpenGL and by the processor, and in Wine 9.0.

It has not been run in a real Windows, on a real PC or on a real Voodoo card. It has not been run on a handheld, and we expect it to be too heavy for an Anbernic RG35XX SP. Nobody has listened to its
sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc 13, nasm, python3 and gcc-mingw-w64-i686. The result is `source/o/PC3D.EXE`, exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music and letters were all made for this game. It isn't made or approved by Microsoft or the owners of 3dfx.

No library is linked in.
