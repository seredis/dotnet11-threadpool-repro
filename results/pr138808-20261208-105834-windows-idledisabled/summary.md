# PR #138808 vs v11.0.0 and .NET 10, native Windows (idle states disabled)

2026-12-08, AMD Ryzen 9 7900X, Microsoft Windows 10.0.26340, Balanced power plan, IDLEDISABLE=1. Server (net10.0, shipped) on cores 0-3, client on cores 6-11 (12 CPUs). Medians of 3 interleaved runs of 10 s after 3 s warmup. 11-rebuilt = v11.0.0 CoreLib rebuilt unchanged as IL (control). 11-pr138808 = PR dotnet/runtime#138808's thread pool files at 2a9e0f44e72 applied to v11.0.0, CoreLib rebuilt as IL (mgravell/runtime v11-pr138808). 11-prplus = that plus the three changes from the comment on the PR (Dispatch MayHaveWork gate, spin poll cadence, SpinUpperLimitWakeFactor 16; mgravell/runtime v11-pr138808-plus).

| cell | row | ops/s | vs .NET 10 | busy (of 12) | p99 µs | cpu µs/op |
|---|---|---:|---:|---:|---:|---:|
| 1 caller | .NET 10 | 25,216 |  | 2.11 | 51 | 83.6 |
| 1 caller | 11.0.0 | 27,425 | +8.8% | 3.46 | 46 | 125.6 |
| 1 caller | 11-rebuilt | 26,286 | +4.2% | 3.52 | 51 | 134.8 |
| 1 caller | 11-pr138808 | 23,451 | -7.0% | 1.36 | 54 | 57.2 |
| 1 caller | 11-prplus | 24,759 | -1.8% | 1.55 | 51 | 63.8 |
| 64 callers | .NET 10 | 911,869 |  | 4.73 | 102 | 5.2 |
| 64 callers | 11.0.0 | 897,711 | -1.6% | 6.14 | 102 | 6.8 |
| 64 callers | 11-rebuilt | 905,313 | -0.7% | 6.06 | 102 | 6.8 |
| 64 callers | 11-pr138808 | 892,422 | -2.1% | 2.26 | 102 | 2.6 |
| 64 callers | 11-prplus | 893,270 | -2.0% | 2.36 | 102 | 2.6 |
| 64 callers, 5 us work | .NET 10 | 745,481 |  | 8.73 | 115 | 11.7 |
| 64 callers, 5 us work | 11.0.0 | 786,386 | +5.5% | 11.13 | 115 | 14.2 |
| 64 callers, 5 us work | 11-rebuilt | 796,835 | +6.9% | 11.23 | 115 | 14.0 |
| 64 callers, 5 us work | 11-pr138808 | 704,710 | -5.5% | 6.12 | 134 | 8.7 |
| 64 callers, 5 us work | 11-prplus | 810,415 | +8.7% | 11.09 | 109 | 13.8 |
| 64 callers, 20 us work | .NET 10 | 523,340 |  | 11.87 | 205 | 22.7 |
| 64 callers, 20 us work | 11.0.0 | 523,713 | +0.1% | 11.85 | 198 | 22.6 |
| 64 callers, 20 us work | 11-rebuilt | 523,571 | +0.0% | 11.80 | 198 | 22.5 |
| 64 callers, 20 us work | 11-pr138808 | 522,800 | -0.1% | 11.79 | 205 | 22.6 |
| 64 callers, 20 us work | 11-prplus | 523,843 | +0.1% | 11.86 | 198 | 22.5 |
| 64 callers, 78% local hits, 1 us work | .NET 10 | 3,456,646 |  | 8.75 | 102 | 2.5 |
| 64 callers, 78% local hits, 1 us work | 11.0.0 | 3,614,989 | +4.6% | 10.97 | 102 | 3.0 |
| 64 callers, 78% local hits, 1 us work | 11-rebuilt | 3,625,516 | +4.9% | 11.00 | 102 | 3.0 |
| 64 callers, 78% local hits, 1 us work | 11-pr138808 | 3,299,034 | -4.6% | 6.07 | 109 | 1.9 |
| 64 callers, 78% local hits, 1 us work | 11-prplus | 3,703,429 | +7.1% | 10.75 | 96 | 2.9 |

Runtime builds: .NET 10 = 10.0.13-servicing.26504.104+4099f83977f4d29604a9aeb971fb0a7bc1d5f699; 11-pr138808 = 11.0.0-dev; 11-prplus = 11.0.0-dev; 11-rebuilt = 11.0.0-dev; 11.0.0 = 11.0.0-rtm.26529.118+297acf930fb0f5c07fd4e51d78e521b4ad2e5d1f
