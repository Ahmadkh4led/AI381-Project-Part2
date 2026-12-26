import io
import json
import unittest
from unittest.mock import patch

import bench


class Tests(unittest.TestCase):
    def test_contract(self):
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b"{}")) as send:
            bench.chat("sample", "مرحبا", 96)
        req = send.call_args.args[0]
        self.assertEqual(req.full_url, bench.BASE + "/api/chat")
        data = json.loads(req.data)
        self.assertEqual(data["messages"], [{"role": "user", "content": "مرحبا"}])
        self.assertFalse(data["stream"])
        self.assertEqual(data["model"], "sample")

    def test_answer(self):
        reply = dict(done=True, message=dict(role="assistant", content="٢"))
        self.assertTrue(bench.check(reply, "2"))
        self.assertFalse(bench.check(reply, "5"))
        reply["done"] = False
        with self.assertRaises(ValueError):
            bench.check(reply)

    def test_summary(self):
        reply = dict(done=True, message=dict(role="assistant", content="5"),
                     eval_count=2, prompt_eval_count=3)
        with patch.object(bench, "resources", return_value=(80, 100)), \
                patch.object(bench, "chat", return_value=reply) as chat, \
                patch("time.perf_counter", side_effect=[0, 1, 2, 4, 5, 8, 9, 13]), \
                patch("sys.stdout", new_callable=io.StringIO) as out:
            bench.experiment("sample", True, 1, 3.6)
        summary = json.loads(out.getvalue().splitlines()[-1])
        self.assertEqual(chat.call_count, 6)
        self.assertEqual(summary["p95"], 4)
        self.assertEqual(summary["p50"], 2.5)
        self.assertAlmostEqual(summary["usd_per_request"], .0025)
        self.assertAlmostEqual(summary["usd_per_1k_output"], 1.25)

    def test_limits(self):
        with patch.object(bench, "read_cgroup", return_value=["200000 100000", "4294967296"]):
            bench.verify_limits()
        with patch.object(bench, "read_cgroup", return_value=["400000 100000", "34359738368"]):
            with self.assertRaises(SystemExit):
                bench.verify_limits()

    def test_local_summary(self):
        from summarize import summarize
        rows = []
        for i in range(3):
            for lang, question, answer in bench.PROMPTS:
                reply = dict(model="fixture", done=True, done_reason="stop", load_duration=0,
                             message=dict(role="assistant", content=answer or "Advice"),
                             eval_count=2, prompt_eval_count=10)
                rows.append(dict(model="fixture", warm=True, repeat=i, lang=lang, prompt=question,
                                 reply=reply, seconds=1, peak_rss=1048576, cpu_s=2,
                                 correct=True if answer else None))
        result = summarize(rows, 3.6)
        self.assertEqual(result["exact"], 6)
        self.assertEqual(result["peak_MiB"], 1)
        self.assertAlmostEqual(result["usd_1k_output"], .5)
        with self.assertRaises(ValueError):
            summarize(rows[:-1], 3.6)

    def test_advice(self):
        from advice import validate
        reply = dict(done=True, done_reason="stop",
                     message=dict(role="assistant", content="١. تدرّب يوميًا.\n٢. ارسم المعادلة."))
        validate(reply, "ar")
        with self.assertRaises(ValueError):
            validate(reply, "en")
        reply["done_reason"] = "length"
        with self.assertRaises(ValueError):
            validate(reply, "ar")
        reply["done_reason"] = "stop"
        reply["message"]["content"] = "1. Practice daily."
        with self.assertRaises(ValueError):
            validate(reply, "en")
