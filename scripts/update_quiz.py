#!/usr/bin/env python3
"""Update a quiz HTML made by this system.
   update_quiz.py in.html out.html             reshuffle the options of every question
   update_quiz.py in.html out.html --keep      keep the order, only add the latest features and fixes
   update_quiz.py in.html quiz.json --extract  get the questions back as JSON, to edit and rebuild"""
import html, json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_quiz import build

def main(src, out, keep, extract):
    page = Path(src).read_text(encoding="utf-8")
    m = re.search(r"window\.QUIZ_DATA=(\{.*?\});</script>", page, re.S)
    if not m:
        sys.exit("No QUIZ_DATA found: this HTML was not made by this system.")
    d = json.loads(m.group(1))
    title = re.search(r"<title>(.*?)</title>", page, re.S)
    short = re.search(r'class="tb-title">(.*?)<span', page, re.S)
    d["title"] = html.unescape(title.group(1)).strip()
    d["short_title"] = html.unescape(short.group(1)).strip() if short else d["title"]
    d["unit"] = "page" if 'class="slide-num">صفحة' in page else "slide"

    if not keep and not extract:
        rng = random.SystemRandom()
        for s in d["slides"]:
            for q in s["questions"]:
                texts = list(q["options"].values())
                right = q["options"][q["answer"]]
                last = [t for t in texts if str(t).strip().lower().rstrip(".").endswith("of the above")]
                movable = [t for t in texts if t not in last]
                for _ in range(100):  # a new order; the right answer may land anywhere, so no letter is favoured
                    new = rng.sample(movable, len(movable))
                    if new != movable or len(movable) < 2:
                        break
                new += last
                if q.get("why"):
                    old = {q["options"][k]: v for k, v in q["why"].items()}
                    q["why"] = {chr(65 + i): old[t] for i, t in enumerate(new) if t in old}
                q["options"] = {chr(65 + i): t for i, t in enumerate(new)}
                q["answer"] = chr(65 + new.index(right))
                # latin option letter standing alone inside an Arabic explanation
                if re.search(r"(الصحيح|الإجابة|الاختيار|اختيار)\s*(هي|هو)?\s*[A-H](?![A-Za-z])", q["expl"]):
                    print(f"FIX expl (mentions an old letter): slide {s['num']} Q{q['n']}: {q['expl']}")
    if extract:
        Path(out).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        return print("extracted ->", out)
    build(d, out, shuffle=False, require_why=False)

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x not in ("--keep", "--extract")]
    if len(a) != 2:
        sys.exit(__doc__)
    main(a[0], a[1], "--keep" in sys.argv, "--extract" in sys.argv)
