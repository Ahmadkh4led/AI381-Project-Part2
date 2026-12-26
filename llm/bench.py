"""Local Ollama smoke test and paired CPU experiment. Python 3.10+."""
import argparse
import json
import math
import os
import statistics
import subprocess
import time
import urllib.request
from pathlib import Path

BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/").removesuffix("/v1")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
OTHER = os.getenv("COMPARE_MODEL", "qwen2.5:1.5b")
TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "180"))
PROMPTS = [
    ("en", "Reply only with the number of absences remaining if 3 of 8 allowed absences were used.", "5"),
    ("ar", "أجب برقم فقط. إذا حضر طالب ٧ من أصل ٩ محاضرات فكم محاضرة غاب؟", "2"),
    ("en", "Give two practical study tips in English for a student who struggles with algebra.", None),
    ("ar", "اقترح بالعربية خطوتين عمليتين لطالب يجد صعوبة في الجبر.", None),
]


def api(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + "/api/" + path, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
        return json.load(response)


def chat(model, prompt, limit, keep="5m"):
    return api("chat", dict(model=model, messages=[dict(role="user", content=prompt)],
                            stream=False, keep_alive=keep,
                            options=dict(temperature=0, seed=42, num_predict=limit, num_ctx=4096)))


def check(reply, expected=None):
    answer = reply["message"]["content"].strip()
    if not reply["done"] or not answer or reply["message"]["role"] != "assistant":
        raise ValueError("Incomplete Ollama reply")
    if expected is None:
        return None
    return answer.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")) == expected


def read_cgroup(*files):
    cmd = ["docker", "compose", "-f", str(Path(__file__).with_name("compose.yaml")),
           "exec", "-T", "ollama", "cat",
           *("/sys/fs/cgroup/" + name for name in files)]
    return subprocess.check_output(cmd, text=True).splitlines()


def verify_limits():
    cpu, memory = read_cgroup("cpu.max", "memory.max")
    quota, period = cpu.split()
    if quota == "max" or int(quota) != 2 * int(period) or memory != str(4 * 2**30):
        raise SystemExit(f"Expected 2 CPUs and 4 GiB, observed cpu.max={cpu}, memory.max={memory}")


def resources():
    lines = read_cgroup("memory.current", "cpu.stat")
    return int(lines[0]), int(dict(line.split() for line in lines[1:])["usage_usec"])


def experiment(model, warm, rounds, hourly):
    # Equalize disk cache and ensure a cold first measured call in each block.
    chat(model, "Hello", 1, 0)
    if warm:
        chat(model, "Hello", 1)
    rows = []
    for _ in range(rounds):
        for lang, prompt, expected in PROMPTS:
            _, before = resources()
            start = time.perf_counter()
            reply = chat(model, prompt, 96, "5m" if warm else 0)
            elapsed = time.perf_counter() - start
            memory, after = resources()
            row = dict(model=model, warm=warm, lang=lang, prompt=prompt, seconds=elapsed,
                       cpu_s=(after-before)/1e6, memory_bytes=memory, correct=check(reply, expected),
                       reply=reply)
            print(json.dumps(row, ensure_ascii=False), flush=True)
            rows.append(row)
    times = sorted(r["seconds"] for r in rows)
    tokens = sum(r["reply"]["eval_count"] for r in rows)
    total = sum(times)
    summary = dict(model=model, warm=warm, n=len(rows), p50=statistics.median(times),
                   p95=times[math.ceil(.95*len(rows))-1], seconds=total, output_tokens=tokens,
                   input_tokens=sum(r["reply"]["prompt_eval_count"] for r in rows),
                   cpu_s=sum(r["cpu_s"] for r in rows), max_post_bytes=max(r["memory_bytes"] for r in rows))
    if hourly is not None:
        cost = hourly * total / 3600
        summary.update(usd_per_request=cost/len(rows), usd_per_1k_output=cost*1000/tokens)
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--usd-hour", type=float)
    args = parser.parse_args()
    if args.benchmark:
        if args.rounds < 1 or OTHER == MODEL or (args.usd_hour is not None and args.usd_hour < 0):
            parser.error("Need positive rounds, distinct tags and nonnegative price")
        verify_limits()
        print(json.dumps([api("version"), api("tags")]), flush=True)
        resources()
        for tag, warm in [(MODEL, False), (MODEL, True), (OTHER, True)]:
            experiment(tag, warm, args.rounds, args.usd_hour)
    else:
        for _, prompt, expected in PROMPTS[:2]:
            reply = chat(MODEL, prompt, 96)
            print(json.dumps(reply, ensure_ascii=False))
            if not check(reply, expected):
                raise SystemExit("Unexpected arithmetic answer")
