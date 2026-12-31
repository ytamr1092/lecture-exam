# mcq-lecture-html

مهارة بتحوّل المحاضرة لأسئلة MCQ في ملف HTML تفاعلي واحد.

- `SKILL.md` — تعليمات المهارة
- `assets/template.html` — التصميم وكود الاختبار
- `scripts/build_quiz.py` — بناء الاختبار من ملف JSON: `python3 scripts/build_quiz.py quiz.json out.html`
- `scripts/update_quiz.py` — إعادة لخبطة أو تحديث اختبار جاهز: `python3 scripts/update_quiz.py in.html out.html [--keep | --extract]`
