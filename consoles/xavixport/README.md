# XaviXPORT Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download xavtenni.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/xavixport/xavtenni.zip)** (214 KB, for a XaviXPORT, in MAME)

**Don't unpack the download.** Put it into MAME's `roms` folder under its own name and start it with:

```sh
mame xavtenni
```

MAME has no cartridge slot for this console. It knows each cartridge as a machine of its own, so our game borrows the name of one of them, XaviX Tennis. MAME warns about wrong check sums. That is expected.

**If you already have a `xavtenni.zip`, keep it in another place and don't overwrite it.** Ours holds only our own game, nothing of the maker.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, every line of the picture placed by its own interrupt, clouds in front, 80 ships and saucers that turn and hit each other, 80 flakes: up to about 250 things at once, the chip can show 256 |
| RACE | a road with bends, every line new, 40 cars and 85 trees in six sizes, sorted by distance |
| CROWD | 200 figures that jump and push each other, 48 crystals, parts of the picture at different speeds, grass in front, water in waves |
| BATTLE | a maze seen from inside, 64 rays and as many textured slices of wall in 62 heights, a colour of its own behind every line, 60 robots, 100 sparks |
| Sound | two tunes of own notes, bass, drums and hits as samples on up to 13 of the chip's 16 voices |

The console's chip puts up to about 250 things on the screen at once. Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4220 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 60, 60 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `B53F850E`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on two computers gave the right number, and the same game built for a PC gives it too.

It has not been run in another emulator, on a handheld or on a real console. MAME marks this console as not working yet, and what it knows of the picture chip was found out by watching the maker's games. A real one may show something else. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=FOLDER bash source/build.sh xavtenni.zip` with [llvm-mos](https://github.com/llvm-mos/llvm-mos) (commit `5421e27`), python3, Pillow and numpy. Two builds on the computer where it was made gave the same file. On a second computer, with the other compiler version `a40207a`, the program part came out different. That build showed the same check number and FPS in a full run.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by the makers of the XaviXPORT.

Parts by others that are linked into it:

- a few small routines of the [llvm-mos](https://github.com/llvm-mos/llvm-mos) compiler (Apache License 2.0 with LLVM exceptions, which asks for nothing in finished programs)
