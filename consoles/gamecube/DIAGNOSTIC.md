# GameCube diagnostic workloads

These DOLs are **diagnostic-only**. They are not part of the PurMark score.
They do not change the shipped `GameCube Benchmark.dol`, its scenes, order,
resolution, or SAME RUN CHECK `DF72F8B4`.

## Default score and VERSION

The default `source/build.sh` still builds the version 2 benchmark.
`main.c` overrides `load.h` `VERSION 3` to `VERSION 2` and now checks that
`VERSION` matches `GC_VERSION`.

The run loop never wrote `pics` or `secs`, so `finish()` kept the internal
score at 0. That stays true for the default build. A separate build,
`source/build-scorefix.sh`, defines `PURMARK_SCORE_FIX` and fills `pics` and
`secs` from the scene ticks. Use that DOL only when you want the internal
score. Do not mix its result with the default PurMark score.

## PART builds

`source/build-parts.sh` builds `-DPART=0` through `-DPART=3`. Each repeats one
scene: FLIGHT, RACE, CROWD, BATTLE.

## Diagnostic DOLs

`source/build-diag.sh` builds:

| DOL | Workload |
|---|---|
| `cpu_jit.dol` | integer CPU / JIT |
| `fp.dol` | floating point |
| `jit_dispatch.dol` | short functions and indirect calls |
| `fifo.dol` | many small GX batches |
| `gpu_fill.dol` | large EFB fills |
| `tex_copy.dol` | texture load and memory copies |
| `audio.dol` | audio DMA |
| `thread_sync.dol` | mutex / condition handoff |

Each writes a `DIAG` marker and its own checksum in memory. Those checksums
are not `DF72F8B4`.
