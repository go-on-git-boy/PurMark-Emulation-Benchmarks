# Android Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download android-benchmark.apk](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/android/android-benchmark.apk)** (173 KB, an app for Android phones, tablets, TV boxes and emulators, for 32 and 64 bit ARM and x86 processors)

Install the file. Android asks whether you allow apps from outside its store. The app needs no permissions.

It is signed with a throwaway key, as test builds are. To put another build over it, remove this one first.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. Full speed shows 60 everywhere. **On a display with more than 60 pictures a second the numbers can't be compared.** |
| THE RUN TOOK | The time of the four scenes. 42 seconds is right. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `D6DAAB0F`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Six full runs on a computer gave the right number in [Android Translation Layer](https://gitlab.com/android_translation_layer/android_translation_layer), which runs Android apps on Linux. Without a graphics chip it reached 34 to 60 pictures a second at 640 by 360 points.

**It has not been run on a phone, a handheld or in an Android emulator.** Only the part for 64 bit x86 has ever run. The parts for ARM and 32 bit x86 come from the same source, but were only built. The app asks for Android 2.2 or later, and nothing older than Android 6 has been tried.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Google.

No library is linked in.
