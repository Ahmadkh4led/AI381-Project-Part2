"""Check bilingual study tips independently of the frozen benchmark."""
import json
import re

import bench

SUFFIX = {
    "en": " Give exactly two numbered lines, one short sentence each. No introduction.",
    "ar": " اكتب سطرين مرقّمين فقط، جملة قصيرة لكل نصيحة، دون مقدمة.",
}


def validate(reply, lang):
    bench.check(reply)
    text = reply["message"]["content"].strip().translate(str.maketrans("١٢", "12"))
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if reply.get("done_reason") != "stop" or len(lines) != 2:
        raise ValueError("Expected two lines and a normal stop")
    alphabet = r"[ء-ي]" if lang == "ar" else r"[a-zA-Z]"
    for n, line in enumerate(lines, 1):
        if not re.match(rf"^{n}[.)-]", line) or not re.search(alphabet, line):
            raise ValueError("Check numbering and language")


if __name__ == "__main__":
    for lang, prompt, _ in bench.PROMPTS[2:]:
        question = prompt + SUFFIX[lang]
        reply = bench.chat(bench.MODEL, question, 192)
        print(json.dumps(dict(lang=lang, prompt=question, reply=reply), ensure_ascii=False), flush=True)
        validate(reply, lang)
