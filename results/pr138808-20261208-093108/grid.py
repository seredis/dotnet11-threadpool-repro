#!/usr/bin/env python3
"""Grid runner: repro rows x cells, interleaved, pinned like the repo's published runs."""
import json, subprocess, statistics, os, sys, time, signal

REPRO = "/home/marc/code/dotnet11-threadpool-repro/src/Repro/bin/Release"
ROOTS = "/home/marc/code/runtime-roots"
SERVER_CPUS = "0-3,12-15"
CLIENT_CPUS = "6-11,18-23"
PORT = "7111"
REPEATS, WARMUP, DURATION = 3, 3, 10
HOME_DOTNET = os.path.expanduser("~/.dotnet/dotnet")

rows = [
    (".NET 10",     HOME_DOTNET,                 f"{REPRO}/net10.0/Repro.dll", {}),
    ("11.0.0",      HOME_DOTNET,                 f"{REPRO}/net11.0/Repro.dll", {}),
    ("11-rebuilt",  f"{ROOTS}/control/dotnet",   f"{REPRO}/net11.0/Repro.dll", {"DOTNET_ROOT": f"{ROOTS}/control"}),
    ("11-pr138808", f"{ROOTS}/pr138808/dotnet",  f"{REPRO}/net11.0/Repro.dll", {"DOTNET_ROOT": f"{ROOTS}/pr138808"}),
]
cells = [
    ("1 caller",                                ["--callers", "1"]),
    ("64 callers",                              ["--callers", "64"]),
    ("64 callers, 5 us work",                   ["--callers", "64", "--work-us", "5"]),
    ("64 callers, 20 us work",                  ["--callers", "64", "--work-us", "20"]),
    ("64 callers, 78% local hits, 1 us work",   ["--callers", "64", "--hit", "0.78", "--work-us", "1"]),
]

outdir = sys.argv[1]
os.makedirs(outdir, exist_ok=True)
raw = open(os.path.join(outdir, "raw.jsonl"), "a", buffering=1)

server = subprocess.Popen(
    ["taskset", "-c", SERVER_CPUS, HOME_DOTNET, "exec", f"{REPRO}/net10.0/Repro.dll",
     "serve", "--port", PORT],
    stdout=subprocess.PIPE, text=True)
line = server.stdout.readline()
assert "listening" in line, line
print(f"server up: {line.strip()}", flush=True)

results = {}
try:
    for rep in range(REPEATS):
        for cell, args in cells:
            for name, dotnet, dll, env in rows:
                cmd = ["taskset", "-c", CLIENT_CPUS, dotnet, "exec", dll,
                       "client", "--port", PORT, "--warmup", str(WARMUP),
                       "--duration", str(DURATION)] + args
                e = dict(os.environ, **env)
                p = subprocess.run(cmd, env=e, capture_output=True, text=True,
                                   timeout=WARMUP + DURATION + 120)
                if p.returncode != 0:
                    print(f"FAIL {name} / {cell}: {p.stderr[-500:]}", flush=True)
                    continue
                r = json.loads(p.stdout.strip().splitlines()[-1])
                r["row"], r["cell"], r["rep"] = name, cell, rep
                raw.write(json.dumps(r) + "\n")
                results.setdefault((cell, name), []).append(r)
                print(f"rep{rep} {cell:42s} {name:12s} {r['ops_per_sec']:>12,.0f} ops/s  "
                      f"busy {r['cpu_cores_busy']:5.2f}  p99 {r['op_latency_us']['p99']:.0f} us  "
                      f"[{r['runtime_build']}]", flush=True)
                time.sleep(1)
finally:
    server.send_signal(signal.SIGTERM)

print("\n== medians ==")
for cell, _ in cells:
    base = None
    for name, *_ in rows:
        rs = results.get((cell, name), [])
        if not rs:
            continue
        ops = statistics.median(r["ops_per_sec"] for r in rs)
        busy = statistics.median(r["cpu_cores_busy"] for r in rs)
        p99 = statistics.median(r["op_latency_us"]["p99"] for r in rs)
        if name == ".NET 10":
            base = ops
        delta = f"{(ops / base - 1) * 100:+.1f}%" if base and name != ".NET 10" else ""
        print(f"{cell:42s} {name:12s} {ops:>12,.0f} {delta:>8s}  busy {busy:5.2f}  p99 {p99:.0f}")
