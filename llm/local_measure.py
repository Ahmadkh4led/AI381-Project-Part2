"""Measure on a Linux Docker host without claiming Lab 6 cgroup limits."""
import json
import os
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import bench


def sample(pid):
    # Include reaped children in CPU time so unloading a runner retains its work.
    def stat(p):
        return p.read_text().rsplit(")", 1)[1].split()

    server = stat(Path(f"/proc/{pid}/stat"))
    records = [server]
    for path in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = stat(path)
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
        if fields[1] == str(pid):
            records.append(fields)
    ticks = sum(sum(map(int, r[11:15])) for r in records)
    rss = sum(int(r[21]) for r in records) * os.sysconf("SC_PAGE_SIZE")
    return ticks / os.sysconf("SC_CLK_TCK"), rss


def emit(**values):
    print(json.dumps(values, ensure_ascii=False), flush=True)


def run(pid, model, warm):
    bench.chat(model, "Hello", 1, 0)
    if warm:
        bench.chat(model, "Hello", 1)
    for index in range(3):
        for lang, prompt, expected in bench.PROMPTS:
            stop = threading.Event()
            samples = []

            def monitor():
                while not stop.wait(.1):
                    samples.append(sample(pid)[1])

            thread = threading.Thread(target=monitor)
            before, initial = sample(pid)
            thread.start()
            try:
                start = time.perf_counter()
                reply = bench.chat(model, prompt, 96, "5m" if warm else 0)
                elapsed = time.perf_counter() - start
            finally:
                stop.set()
                thread.join()
            after, final = sample(pid)
            emit(model=model, warm=warm, repeat=index, lang=lang, prompt=prompt,
                 seconds=elapsed, cpu_s=after-before, peak_rss=max([initial, final]+samples),
                 correct=bench.check(reply, expected), reply=reply)


if __name__ == "__main__":
    if bench.BASE not in ("http://localhost:11434", "http://127.0.0.1:11434"):
        raise SystemExit("Requires the local Compose server")
    container = subprocess.check_output(["docker", "compose", "-f", str(Path(__file__).with_name("compose.yaml")),
                                         "ps", "-q", "ollama"], text=True).strip()
    pid = int(subprocess.check_output(["docker", "inspect", "-f", "{{.State.Pid}}", container]))
    if Path(f"/proc/{pid}/comm").read_text().strip() != "ollama":
        raise SystemExit("Ollama PID unavailable on this Linux host")
    emit(start=datetime.now(timezone.utc).isoformat(), server=bench.api("version"),
         limits=bench.read_cgroup("cpu.max", "memory.max"), tags=bench.api("tags"))
    for tag, warm in [(bench.MODEL, False), (bench.MODEL, True), (bench.OTHER, True)]:
        run(pid, tag, warm)
