#!/usr/bin/env python3
"""Build an interactive MCQ HTML from a JSON file: build_quiz.py quiz.json out.html"""
import hashlib, html, json, random, sys
from collections import Counter
from pathlib import Path

def build(d, out, shuffle=True, require_why=True):
    errors, slides, seen_num, seen_q = [], d.get("slides") or [], set(), set()
    for key in ("title", "short_title"):
        if not d.get(key):
            errors.append(f"missing '{key}'")
    if not slides:
        errors.append("no slides")
    for s in slides:
        num = s.get("num")
        if not isinstance(num, int) or num in seen_num:
            errors.append(f"slide num must be a unique integer: {num!r}")
        seen_num.add(num)
        if not s.get("topic") or not s.get("questions"):
            errors.append(f"slide {num}: needs topic and at least one question")
        for i, q in enumerate(s.get("questions") or [], 1):
            q["n"] = i
            tag, opts = f"slide {num} Q{i}", q.get("options") or {}
            if not q.get("text") or not q.get("expl"):
                errors.append(f"{tag}: missing text or expl")
            if list(opts) != list("ABCDEFGH")[:len(opts)] or len(opts) < 2:
                errors.append(f"{tag}: options must be keyed A, B, C... in order")
            if q.get("answer") not in opts:
                errors.append(f"{tag}: answer is not one of the options")
            if len({str(v).strip().lower() for v in opts.values()}) != len(opts):
                errors.append(f"{tag}: duplicate options")
            wrong = set(opts) - {q.get("answer")}
            why = q.get("why") or {}
            if (require_why or why) and (set(why) != wrong or not all(str(v).strip() for v in why.values())):
                errors.append(f"{tag}: 'why' needs an Arabic reason for each wrong option {sorted(wrong)}")
            stem = (q.get("text", "").strip().lower(), tuple(sorted(map(str, opts.values()))))
            if stem in seen_q:
                errors.append(f"{tag}: repeats an earlier question")
            seen_q.add(stem)
    if errors:
        sys.exit("\n".join(errors))

    # Every question is shuffled; only "all/none of the above" stays last.
    for s in slides if shuffle else []:
        for q in s["questions"]:
            items = list(q["options"].items())
            random.Random(f"{s['num']}|{q['text']}").shuffle(items)
            items.sort(key=lambda kv: str(kv[1]).strip().lower().rstrip(".").endswith("of the above"))
            q["options"] = {chr(65 + i): v for i, (_, v) in enumerate(items)}
            if q.get("why"):
                q["why"] = {chr(65 + i): q["why"][k] for i, (k, _) in enumerate(items) if k in q["why"]}
            q["answer"] = next(chr(65 + i) for i, (k, _) in enumerate(items) if k == q["answer"])

    total = sum(len(s["questions"]) for s in slides)
    page = (Path(__file__).parent.parent / "assets" / "template.html").read_text(encoding="utf-8")
    unit = d.get("unit", "slide")
    if unit == "page":  # both Arabic nouns are feminine, so plain replacement stays grammatical
        for a, b in (("الشرائح", "الصفحات"), ("شرائح", "صفحات"), ("الشريحة", "الصفحة"), ("شريحة", "صفحة")):
            page = page.replace(a, b)
    # progress is stored per quiz, so two lectures never overwrite each other
    key = "mcq_" + hashlib.sha1(json.dumps(slides, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]
    page = page.replace("nonInsulinQuiz", key)
    page = page.replace("__KEY__", key).replace("__TOTAL__", str(total))
    page = page.replace("__TITLE__", html.escape(d["title"])).replace("__SHORT__", html.escape(d["short_title"]))
    data = json.dumps({"slides": slides}, ensure_ascii=False).replace("<", "\\u003c")
    # the title also appears inside JS strings
    page = page.replace("__QUIZ_DATA__", data)
    Path(out).write_text(page, encoding="utf-8")
    dist = Counter(q["answer"] for s in slides for q in s["questions"])
    print(f"OK: {total} questions, {len(slides)} {unit}s -> {out}")
    print("answer letters:", dict(sorted(dist.items())))

def main(src, out):
    build(json.loads(Path(src).read_text(encoding="utf-8")), out)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
