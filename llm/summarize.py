"""Summarize one complete local_measure.py capture with a hypothetical hourly rate."""
import argparse
import json
import math
import statistics
from collections import Counter
from pathlib import Path

from bench import PROMPTS, check


def summarize(rows, rate):
    expected = Counter((i, lang, prompt) for i in range(3) for lang, prompt, _ in PROMPTS)
    if Counter((r["repeat"], r["lang"], r["prompt"]) for r in rows) != expected:
        raise ValueError("Missing, duplicated or unexpected prompts")
    answers = {prompt: answer for _, prompt, answer in PROMPTS}
    for r in rows:
        if (r["model"] != r["reply"]["model"] or r["cpu_s"] < 0 or
                check(r["reply"], answers[r["prompt"]]) != r["correct"]):
            raise ValueError("Invalid measurement")
    times = sorted(r["seconds"] for r in rows)
    total = sum(times)
    tokens = sum(r["reply"]["eval_count"] for r in rows)
    cost = rate * total / 3600
    return dict(model=rows[0]["model"], warm=rows[0]["warm"], n=len(rows),
                exact=sum(r["correct"] is True for r in rows),
                truncated=sum(r["reply"]["done_reason"] == "length" for r in rows),
                input_tokens=sum(r["reply"]["prompt_eval_count"] for r in rows),
                output_tokens=tokens, seconds=total, p50=statistics.median(times),
                p95=times[math.ceil(.95*len(rows))-1],
                load_s=sum(r["reply"]["load_duration"] for r in rows)/1e9,
                cpu_s=sum(r["cpu_s"] for r in rows),
                peak_MiB=max(r["peak_rss"] for r in rows)/2**20,
                usd_request=cost/len(rows), usd_1k_output=cost*1000/tokens)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("capture", type=Path)
    parser.add_argument("--usd-hour", required=True, type=float)
    args = parser.parse_args()
    if not math.isfinite(args.usd_hour) or args.usd_hour < 0:
        parser.error("Invalid hourly rate")
    meta, *rows = map(json.loads, args.capture.read_text(encoding="utf8").splitlines())
    groups = {}
    for row in rows:
        groups.setdefault((row["model"], row["warm"]), []).append(row)
    if len(groups) != 3 or sum(warm for _, warm in groups) != 2:
        parser.error("Expected one cold and two warm blocks")
    for block in groups.values():
        print(json.dumps(summarize(block, args.usd_hour)))
