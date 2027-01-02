# Build

`bash source/build.sh "GameCube Benchmark.dol"` with devkitPro installed, or with Docker alone. It is made from the Dreamcast's files with `tools/pm3 game gamecube`.

The default build is the scored version 2 DOL. `bash source/build-scorefix.sh` is a separate build that fills `pics` and `secs`. `bash source/build-parts.sh` builds one DOL per scene. `bash source/build-diag.sh` builds the diagnostic-only DOLs in `DIAGNOSTIC.md`. Those diagnostic DOLs are not part of the PurMark score.
