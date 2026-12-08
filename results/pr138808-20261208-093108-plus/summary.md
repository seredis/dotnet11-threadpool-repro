# PR #138808 + three changes (default idle states)

Ryzen 9 7900X, Pop!_OS kernel 7.2.6, default power settings (powersave governor, all idle states) unless noted. Server (net10.0, shipped 10.0.10) on CPUs 0-3,12-15; client on 6-11,18-23. Medians of 3 interleaved runs of 10 s after 3 s warmup. 11-rebuilt = v11.0.0 CoreLib rebuilt unchanged as IL (control). 11-pr138808 = PR dotnet/runtime#138808's thread pool files at 2a9e0f44e72 applied to v11.0.0, CoreLib rebuilt as IL. 11-prplus = that plus the three changes from the comment on the PR (Dispatch MayHaveWork gate, spin poll cadence, SpinUpperLimitWakeFactor 16). Runtime clone/branches: /home/marc/code/runtime-pr138808.

| cell | row | ops/s | vs .NET 10 | busy (of 12) | p99 µs | cpu µs/op |
|---|---|---:|---:|---:|---:|---:|
| 1 caller | .NET 10 | 52,477 |  | 2.62 | 28 | 50.6 |
| 1 caller | 11-prplus | 50,435 | -3.9% | 1.48 | 29 | 29.4 |
| 1 caller | 11-pr138808 | 44,665 | -14.9% | 1.19 | 33 | 26.5 |
| 64 callers | .NET 10 | 1,295,280 |  | 10.80 | 78 | 8.4 |
| 64 callers | 11-prplus | 1,535,709 | +18.6% | 5.95 | 63 | 3.9 |
| 64 callers | 11-pr138808 | 1,420,129 | +9.6% | 2.85 | 74 | 2.0 |
| 64 callers, 5 us work | .NET 10 | 992,266 |  | 11.25 | 94 | 11.3 |
| 64 callers, 5 us work | 11-prplus | 993,873 | +0.2% | 10.92 | 98 | 11.0 |
| 64 callers, 5 us work | 11-pr138808 | 735,331 | -25.9% | 7.89 | 442 | 10.7 |
| 64 callers, 20 us work | .NET 10 | 406,132 |  | 11.28 | 246 | 27.8 |
| 64 callers, 20 us work | 11-prplus | 409,983 | +0.9% | 11.24 | 254 | 27.4 |
| 64 callers, 20 us work | 11-pr138808 | 365,688 | -10.0% | 9.68 | 360 | 26.3 |
| 64 callers, 78% local hits, 1 us work | .NET 10 | 4,053,651 |  | 11.04 | 86 | 2.7 |
| 64 callers, 78% local hits, 1 us work | 11-prplus | 4,061,770 | +0.2% | 10.52 | 86 | 2.6 |
| 64 callers, 78% local hits, 1 us work | 11-pr138808 | 2,164,595 | -46.6% | 4.33 | 475 | 2.0 |
