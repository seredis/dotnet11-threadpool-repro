"""Native Windows run of PR dotnet/runtime#138808 against .NET 10 and 11.0.0: the Windows side of
results/pr138808-20261208-093108* (Linux), same cells, same pinning, rows in one interleaved grid.

Rows:
  .NET 10      shipped 10.0.x (installed dotnet)
  11.0.0       shipped 11.0.0 (installed dotnet)
  11-rebuilt   v11.0.0 CoreLib rebuilt unchanged as IL (control for the swap)
  11-pr138808  the PR's thread pool files applied to v11.0.0 (mgravell/runtime v11-pr138808)
  11-prplus    that plus the three changes from the PR thread (mgravell/runtime v11-pr138808-plus)

Each patched root is a copy of the shipped 11.0.0 runtime (dotnet.exe, host/, shared/Microsoft.NETCore.App/11.0.0)
with System.Private.CoreLib.dll replaced by the IL build from
`build.cmd clr.corelib -c Release /p:RunAnalyzers=false` (artifacts/bin/coreclr/windows.x64.Release/IL/).

Setup (from the repo root):
    dotnet publish src/Repro -c Release -o artifacts/pr138808-windows/app/net10 -p:Tfm=net10.0
    dotnet publish src/Repro -c Release -o artifacts/pr138808-windows/app/net11 -p:Tfm=net11.0

Usage: python tools/pr138808-windows.py [repeats] [--idle-disabled]
  --idle-disabled sets powercfg IDLEDISABLE=1 for the run (restored to 0 after); no elevation needed.
The CPU masks assume a 12-core/24-thread part (Windows numbers SMT siblings adjacently):
server cores 0-3, client cores 6-11, matching Linux CPUs 0-3,12-15 / 6-11,18-23.
"""
import json, os, statistics, subprocess, sys, time, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "artifacts" / "pr138808-windows" / "app"
ROOTS = Path(os.environ.get("PR138808_ROOTS", r"C:\Code\runtime-roots"))
SHIPPED = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "dotnet" / "dotnet.exe"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
IDLE_DISABLED = "--idle-disabled" in sys.argv
REPEATS, WARMUP, DURATION = int(args[0]) if args else 3, 3, 10
SERVER_MASK, CLIENT_MASK = "FF", "FFF000"
PORT = "7111"
stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
OUT = ROOT / "results" / (f"pr138808-{stamp}-windows" + ("-idledisabled" if IDLE_DISABLED else ""))
OUT.mkdir(parents=True)

ROWS = [
    (".NET 10", str(SHIPPED), "net10", None),
    ("11.0.0", str(SHIPPED), "net11", None),
    ("11-rebuilt", str(ROOTS / "control" / "dotnet.exe"), "net11", ROOTS / "control"),
    ("11-pr138808", str(ROOTS / "pr138808" / "dotnet.exe"), "net11", ROOTS / "pr138808"),
    ("11-prplus", str(ROOTS / "prplus" / "dotnet.exe"), "net11", ROOTS / "prplus"),
]
CELLS = [
    ("1 caller", ["--callers", "1"]),
    ("64 callers", ["--callers", "64"]),
    ("64 callers, 5 us work", ["--callers", "64", "--work-us", "5"]),
    ("64 callers, 20 us work", ["--callers", "64", "--work-us", "20"]),
    ("64 callers, 78% local hits, 1 us work", ["--callers", "64", "--hit", "0.78", "--work-us", "1"]),
]


def set_idle(v):
    subprocess.run(["powercfg", "/setacvalueindex", "scheme_current", "sub_processor", "IDLEDISABLE", v], check=True)
    subprocess.run(["powercfg", "/setactive", "scheme_current"], check=True)
    time.sleep(1)


def affinity_cmd(mask, argv):
    # a string, so cmd sees start's empty title as "" (list2cmdline would escape it to \"\")
    return f'cmd /c start "" /b /wait /affinity {mask} ' + subprocess.list2cmdline(argv)


def env_for(root):
    e = {k: v for k, v in os.environ.items() if not k.startswith("DOTNET_")}
    if root:
        e["DOTNET_ROOT"] = str(root)
        e["DOTNET_MULTILEVEL_LOOKUP"] = "0"
    return e


def measure(dotnet, tfm, root, cell_args):
    cmd = affinity_cmd(CLIENT_MASK, [dotnet, "exec", str(APP / tfm / "Repro.dll"), "client", "--port", PORT,
                                     "--warmup", str(WARMUP), "--duration", str(DURATION), *cell_args])
    out = subprocess.run(cmd, text=True, capture_output=True, env=env_for(root), timeout=WARMUP + DURATION + 120)
    lines = [l for l in out.stdout.splitlines() if l.startswith("{")]
    return json.loads(lines[-1]) if lines else {"error": (out.stderr or out.stdout)[-2000:]}


results = []
if IDLE_DISABLED:
    set_idle("1")
server = subprocess.Popen(affinity_cmd(SERVER_MASK, [str(SHIPPED), "exec", str(APP / "net10" / "Repro.dll"),
                                                     "serve", "--port", PORT]),
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env_for(None))
time.sleep(2)
try:
    with open(OUT / "raw.jsonl", "w") as raw:
        for rep in range(REPEATS):
            for cell, cell_args in CELLS:
                for row, dotnet, tfm, root in ROWS:
                    r = measure(dotnet, tfm, root, cell_args) | {"row": row, "cell": cell, "rep": rep}
                    results.append(r)
                    raw.write(json.dumps(r) + "\n"); raw.flush()
                    print(f"rep{rep} {cell:40} {row:12} "
                          + (f"{r['ops_per_sec']:>12,.0f} busy {r['cpu_cores_busy']:5.2f} "
                             f"p99 {r['op_latency_us']['p99']:.0f} [{r['runtime_build']}]"
                             if "ops_per_sec" in r else "ERROR " + r["error"][:300]), flush=True)
                    time.sleep(1)
finally:
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(server.pid)], capture_output=True)
    if IDLE_DISABLED:
        set_idle("0")

med = lambda xs: statistics.median(xs) if xs else float("nan")
ok = [r for r in results if "ops_per_sec" in r]
first = ok[0] if ok else {}
lines = [f"# PR #138808 vs v11.0.0 and .NET 10, native Windows ({'idle states disabled' if IDLE_DISABLED else 'default idle states'})", "",
         f"{datetime.date.today()}, AMD Ryzen 9 7900X, {first.get('os', 'Windows')}, Balanced power plan"
         f"{', IDLEDISABLE=1' if IDLE_DISABLED else ''}. Server (net10.0, shipped) on cores 0-3, client on cores 6-11 (12 CPUs). "
         f"Medians of {REPEATS} interleaved runs of {DURATION} s after {WARMUP} s warmup. "
         "11-rebuilt = v11.0.0 CoreLib rebuilt unchanged as IL (control). 11-pr138808 = PR dotnet/runtime#138808's thread pool "
         "files at 2a9e0f44e72 applied to v11.0.0, CoreLib rebuilt as IL (mgravell/runtime v11-pr138808). 11-prplus = that plus "
         "the three changes from the comment on the PR (Dispatch MayHaveWork gate, spin poll cadence, SpinUpperLimitWakeFactor 16; "
         "mgravell/runtime v11-pr138808-plus).", "",
         "| cell | row | ops/s | vs .NET 10 | busy (of 12) | p99 µs | cpu µs/op |", "|---|---|---:|---:|---:|---:|---:|"]
for cell, _ in CELLS:
    base = med([r["ops_per_sec"] for r in ok if r["cell"] == cell and r["row"] == ".NET 10"])
    for row, *_ in ROWS:
        rs = [r for r in ok if r["cell"] == cell and r["row"] == row]
        if not rs:
            continue
        ops = med([r["ops_per_sec"] for r in rs])
        vs = "" if row == ".NET 10" else f"{(ops / base - 1) * 100:+.1f}%"
        lines.append(f"| {cell} | {row} | {ops:,.0f} | {vs} | {med([r['cpu_cores_busy'] for r in rs]):.2f} | "
                     f"{med([r['op_latency_us']['p99'] for r in rs]):.0f} | {med([r['cpu_us_per_op'] for r in rs]):.1f} |")
builds = sorted({(r["row"], r["runtime_build"]) for r in ok})
lines += ["", "Runtime builds: " + "; ".join(f"{a} = {b}" for a, b in builds), ""]
(OUT / "summary.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
print(OUT / "summary.md")
