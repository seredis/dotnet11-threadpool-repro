# C1-only run (C2/C3 disabled via sysfs)

Ryzen 9 7900X, Pop!_OS kernel 7.2.6, default power settings (powersave governor, all idle states) unless noted. Server (net10.0, shipped 10.0.10) on CPUs 0-3,12-15; client on 6-11,18-23. Medians of 3 interleaved runs of 10 s after 3 s warmup. 11-rebuilt = v11.0.0 CoreLib rebuilt unchanged as IL (control). 11-pr138808 = PR dotnet/runtime#138808's thread pool files at 2a9e0f44e72 applied to v11.0.0, CoreLib rebuilt as IL. 11-prplus = that plus the three changes from the comment on the PR (Dispatch MayHaveWork gate, spin poll cadence, SpinUpperLimitWakeFactor 16). Runtime clone/branches: /home/marc/code/runtime-pr138808. Idle states C2 (18 µs) and C3 (350 µs) disabled on every CPU; POLL and C1 left enabled.

| cell | row | ops/s | vs .NET 10 | busy (of 12) | p99 µs | cpu µs/op |
|---|---|---:|---:|---:|---:|---:|
| 1 caller | .NET 10 | 52,373 |  | 2.67 | 28 | 50.7 |
| 1 caller | 11.0.0 | 51,008 | -2.6% | 3.53 | 32 | 69.3 |
| 1 caller | 11-prplus | 50,771 | -3.1% | 1.48 | 28 | 29.3 |
| 1 caller | 11-pr138808 | 44,993 | -14.1% | 1.20 | 31 | 26.6 |
| 64 callers, 5 us work | .NET 10 | 995,009 |  | 11.27 | 94 | 11.3 |
| 64 callers, 5 us work | 11.0.0 | 642,607 | -35.4% | 7.41 | 410 | 11.5 |
| 64 callers, 5 us work | 11-prplus | 993,553 | -0.1% | 10.88 | 98 | 11.0 |
| 64 callers, 5 us work | 11-pr138808 | 753,750 | -24.2% | 7.89 | 377 | 10.6 |
| 64 callers, 78% local hits, 1 us work | .NET 10 | 4,053,693 |  | 11.05 | 86 | 2.7 |
| 64 callers, 78% local hits, 1 us work | 11.0.0 | 2,851,279 | -29.7% | 7.40 | 172 | 2.6 |
| 64 callers, 78% local hits, 1 us work | 11-prplus | 4,094,612 | +1.0% | 10.68 | 86 | 2.6 |
| 64 callers, 78% local hits, 1 us work | 11-pr138808 | 2,136,848 | -47.3% | 4.19 | 508 | 2.0 |
