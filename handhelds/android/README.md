# Android Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download android-benchmark.apk](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/android/android-benchmark.apk)** (173 KB, an app for Android phones, tablets, TV boxes and emulators, for 32 and 64 bit ARM and x86 processors)

Install the file. Android asks whether you allow apps from outside its store. The app needs no permissions.

It is signed with a throwaway key, as test builds are. To put another build over it, remove this one first.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 80 ships and saucers with light, haze and glowing engines over a land with trees and water |
| RACE | a road between houses with lamps, 64 cars with shadows |
| CROWD | 54 figures of 14 parts each that find their way between crates and push each other |
| BATTLE | 200 balls that push each other, 1,500 sparks, 24 fires whose picture is made anew every time, 12 beams, and the finished view laid over itself so that it shines |
| Sound | music and effects of the game's own mixer in stereo, 44,100 points a second |

The graphics chip draws everything with OpenGL ES 2.0, over the whole display. Each scene has 600 steps in real time. A slow device shows fewer pictures, but the run takes 42 seconds as long as no scene falls below 15 pictures a second.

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

**It has not been run on a phone, a handheld or in an Android emulator.** Only the part for 64 bit x86 has ever run. The parts for ARM and 32 bit x86 come from the same source, but were only built. The app asks for Android 2.2 or later, and nothing older than Android 6 has been tried. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`JDK8=FOLDER bash source/android/build.sh android-benchmark.apk` on Ubuntu 24.04 with clang, lld, a JDK 8, python3 and the packages libandroid-23-java, dalvik-exchange, aapt, apksigner and zipalign. Two builds on the computer where it was made had the same contents. Only the signature differs, because every build makes a new key. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Google.

No library is linked in.
