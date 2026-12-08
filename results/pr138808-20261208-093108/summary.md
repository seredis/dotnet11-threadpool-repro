# PR #138808 vs v11.0.0 and .NET 10 (default idle states)

Ryzen 9 7900X, Pop!_OS kernel 7.2.6, default power settings (powersave governor, all idle states) unless noted. Server (net10.0, shipped 10.0.10) on CPUs 0-3,12-15; client on 6-11,18-23. Medians of 3 interleaved runs of 10 s after 3 s warmup. 11-rebuilt = v11.0.0 CoreLib rebuilt unchanged as IL (control). 11-pr138808 = PR dotnet/runtime#138808's thread pool files at 2a9e0f44e72 applied to v11.0.0, CoreLib rebuilt as IL. 11-prplus = that plus the three changes from the comment on the PR (Dispatch MayHaveWork gate, spin poll cadence, SpinUpperLimitWakeFactor 16). Runtime clone/branches: /home/marc/code/runtime-pr138808.

| cell | row | ops/s | vs .NET 10 | busy (of 12) | p99 µs | cpu µs/op |
|---|---|---:|---:|---:|---:|---:|
| 1 caller | .NET 10 | 47,954 |  | 2.55 | 33 | 51.7 |
| 1 caller | 11.0.0 | 47,270 | -1.4% | 3.23 | 33 | 62.1 |
| 1 caller | 11-rebuilt | 46,838 | -2.3% | 3.43 | 33 | 68.4 |
| 1 caller | 11-pr138808 | 40,883 | -14.7% | 1.10 | 39 | 26.8 |
| 64 callers | .NET 10 | 1,172,553 |  | 10.02 | 98 | 8.5 |
| 64 callers | 11.0.0 | 1,236,827 | +5.5% | 7.30 | 197 | 5.9 |
| 64 callers | 11-rebuilt | 1,237,533 | +5.5% | 7.35 | 205 | 5.9 |
| 64 callers | 11-pr138808 | 1,373,686 | +17.2% | 2.78 | 78 | 2.0 |
| 64 callers, 5 us work | .NET 10 | 986,501 |  | 11.24 | 98 | 11.4 |
| 64 callers, 5 us work | 11.0.0 | 639,051 | -35.2% | 7.39 | 426 | 11.6 |
| 64 callers, 5 us work | 11-rebuilt | 621,096 | -37.0% | 7.17 | 475 | 11.6 |
| 64 callers, 5 us work | 11-pr138808 | 730,719 | -25.9% | 7.87 | 459 | 10.7 |
| 64 callers, 20 us work | .NET 10 | 404,933 |  | 11.23 | 254 | 27.7 |
| 64 callers, 20 us work | 11.0.0 | 326,080 | -19.5% | 9.17 | 623 | 28.0 |
| 64 callers, 20 us work | 11-rebuilt | 342,415 | -15.4% | 9.39 | 557 | 27.5 |
| 64 callers, 20 us work | 11-pr138808 | 367,091 | -9.3% | 9.63 | 328 | 26.2 |
| 64 callers, 78% local hits, 1 us work | .NET 10 | 4,060,858 |  | 11.04 | 86 | 2.7 |
| 64 callers, 78% local hits, 1 us work | 11.0.0 | 2,831,043 | -30.3% | 7.36 | 180 | 2.6 |
| 64 callers, 78% local hits, 1 us work | 11-rebuilt | 2,816,126 | -30.7% | 7.32 | 180 | 2.6 |
| 64 callers, 78% local hits, 1 us work | 11-pr138808 | 2,153,440 | -47.0% | 4.27 | 492 | 2.0 |
