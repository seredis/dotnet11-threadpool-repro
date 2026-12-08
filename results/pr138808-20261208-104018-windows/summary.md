# PR #138808 vs v11.0.0 and .NET 10, native Windows (default idle states)

2026-12-08, AMD Ryzen 9 7900X, Microsoft Windows 10.0.26340, Balanced power plan. Server (net10.0, shipped) on cores 0-3, client on cores 6-11 (12 CPUs). Medians of 3 interleaved runs of 10 s after 3 s warmup. 11-rebuilt = v11.0.0 CoreLib rebuilt unchanged as IL (control). 11-pr138808 = PR dotnet/runtime#138808's thread pool files at 2a9e0f44e72 applied to v11.0.0, CoreLib rebuilt as IL (mgravell/runtime v11-pr138808). 11-prplus = that plus the three changes from the comment on the PR (Dispatch MayHaveWork gate, spin poll cadence, SpinUpperLimitWakeFactor 16; mgravell/runtime v11-pr138808-plus).

| cell | row | ops/s | vs .NET 10 | busy (of 12) | p99 µs | cpu µs/op |
|---|---|---:|---:|---:|---:|---:|
| 1 caller | .NET 10 | 19,273 |  | 1.34 | 74 | 69.9 |
| 1 caller | 11.0.0 | 24,706 | +28.2% | 3.08 | 58 | 123.8 |
| 1 caller | 11-rebuilt | 24,629 | +27.8% | 3.14 | 58 | 126.0 |
| 1 caller | 11-pr138808 | 19,605 | +1.7% | 1.38 | 70 | 68.6 |
| 1 caller | 11-prplus | 25,909 | +34.4% | 2.05 | 54 | 79.7 |
| 64 callers | .NET 10 | 925,023 |  | 2.22 | 115 | 2.3 |
| 64 callers | 11.0.0 | 968,308 | +4.7% | 4.51 | 109 | 4.6 |
| 64 callers | 11-rebuilt | 895,304 | -3.2% | 4.26 | 115 | 4.8 |
| 64 callers | 11-pr138808 | 862,928 | -6.7% | 1.60 | 115 | 1.9 |
| 64 callers | 11-prplus | 988,620 | +6.9% | 5.23 | 102 | 5.3 |
| 64 callers, 5 us work | .NET 10 | 688,078 |  | 7.45 | 147 | 11.0 |
| 64 callers, 5 us work | 11.0.0 | 815,348 | +18.5% | 10.75 | 141 | 13.2 |
| 64 callers, 5 us work | 11-rebuilt | 782,042 | +13.7% | 9.86 | 141 | 12.7 |
| 64 callers, 5 us work | 11-pr138808 | 679,274 | -1.3% | 7.00 | 154 | 10.4 |
| 64 callers, 5 us work | 11-prplus | 913,370 | +32.7% | 11.55 | 109 | 12.7 |
| 64 callers, 20 us work | .NET 10 | 524,949 |  | 11.84 | 205 | 22.6 |
| 64 callers, 20 us work | 11.0.0 | 526,447 | +0.3% | 11.86 | 205 | 22.6 |
| 64 callers, 20 us work | 11-rebuilt | 525,998 | +0.2% | 11.81 | 205 | 22.5 |
| 64 callers, 20 us work | 11-pr138808 | 526,786 | +0.4% | 11.83 | 205 | 22.4 |
| 64 callers, 20 us work | 11-prplus | 528,077 | +0.6% | 11.87 | 198 | 22.5 |
| 64 callers, 78% local hits, 1 us work | .NET 10 | 3,182,914 |  | 7.20 | 122 | 2.3 |
| 64 callers, 78% local hits, 1 us work | 11.0.0 | 3,723,111 | +17.0% | 10.70 | 109 | 2.9 |
| 64 callers, 78% local hits, 1 us work | 11-rebuilt | 3,835,493 | +20.5% | 10.81 | 102 | 2.8 |
| 64 callers, 78% local hits, 1 us work | 11-pr138808 | 3,230,296 | +1.5% | 6.75 | 122 | 2.1 |
| 64 callers, 78% local hits, 1 us work | 11-prplus | 4,047,235 | +27.2% | 11.44 | 90 | 2.8 |

Runtime builds: .NET 10 = 10.0.13-servicing.26504.104+4099f83977f4d29604a9aeb971fb0a7bc1d5f699; 11-pr138808 = 11.0.0-dev; 11-prplus = 11.0.0-dev; 11-rebuilt = 11.0.0-dev; 11.0.0 = 11.0.0-rtm.26529.118+297acf930fb0f5c07fd4e51d78e521b4ad2e5d1f
