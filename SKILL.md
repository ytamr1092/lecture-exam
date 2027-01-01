---
name: mcq-lecture-html
description: Turn an uploaded lecture or study file (PDF, PowerPoint, Word, images, text) into an interactive Arabic MCQ quiz as a single HTML file, with instant correction, Arabic explanations, per-slide scores and progress. Use whenever the user uploads a lecture or file and asks for questions, MCQs, a quiz or a test (اعملي أسئلة، MCQ، كويز، امتحان على المحاضرة), even if they don't mention HTML. Use this instead of producing a PDF of questions.
---

# MCQ lecture to HTML

The deliverable is one offline HTML file, not a PDF or a list in chat. The design and all features live in `assets/template.html`; you only write the questions. Never hand-write or edit the HTML.

## 1. Read the whole file
Go through every slide or page, including pictures. Diagrams, tables and classification trees are often only visible as images, so render the pages (e.g. `pdftoppm -r 60 -png`; convert PPTX to PDF with LibreOffice first) and look at them. Record the real slide/page number of each point. If part of the file is unreadable, tell the user which part.

## 2. Write the questions
- Cover every testable fact, grouped by slide, in slide order. Skip title, outline and thank-you slides. Do not cap the number: usually 1-6 per slide, more for dense tables. If the user gives a number, follow it.
- Use only what the file says, so the student is examined on their lecture. If the file looks wrong or contradicts itself, keep the file's answer and say so in `expl`, and mention it to the user.
- Question and options in the lecture's language (usually English medical terms). `expl` in simple Arabic: why the answer is right, citing the slide, keeping terms in English.
- Vary the styles: definition, mechanism, "which of the following", NOT/except, short clinical scenario when the content supports it.
- One clearly correct answer, 4 options, plausible distractors from the same topic, similar length so the longest one doesn't give it away.
- Diagrams: ask about their labels and steps in words ("In the diagram of ..."), since the quiz shows no images.
- MCQs already printed in the file: copy the question and all its options (the build shuffles their order like any other). If an option points to letters ("Both A and B"), rewrite it with the option texts. If the answer isn't printed, say so in `expl`.
- The user wants options jumbled, never in a predictable order: the build shuffles every question. So never refer to option letters in `expl`.
- Every wrong option gets its own reason in `why`: what that option actually is, or which detail in it is false. "Not mentioned on the slide" alone teaches nothing.
- `expl` and `why` are full Arabic sentences that start with an Arabic word, with English only for terms. Never answer with a copied English line after "السلايد:", because mixed lines are hard to read.
- For long lectures, write the JSON in several parts and merge them with a small script, so late slides get the same care as early ones.

## 3. quiz.json
```json
{
  "title": "Pharmacology - Endocrine: Non-insulin antidiabetics",
  "short_title": "Pharma - DM drugs",
  "unit": "slide",
  "slides": [
    {"num": 6, "topic": "Sulfonylureas: mechanism of action", "questions": [
      {"text": "Sulfonylureas stimulate insulin secretion by binding to:",
       "options": {"A": "Sulfonylurea receptors on beta cells", "B": "GLP-1 receptors", "C": "PPAR-gamma", "D": "SGLT2"},
       "answer": "A",
       "why": {"B": "مستقبلات GLP-1 بتشتغل عليها أدوية الحقن زي liraglutide، مش السلفونيل يوريا.",
               "C": "ده هدف أدوية thiazolidinediones اللي بتحسن حساسية الإنسولين.",
               "D": "ده الناقل اللي بتقفله أدوية gliflozins في الكلى."},
       "expl": "السلايد يذكر إنها بترتبط بمستقبلات السلفونيل يوريا على غشاء خلية بيتا."}
    ]}
  ]
}
```
Use `"unit": "page"` for documents without slides. Question numbers are added automatically. Titles may be Arabic; avoid double quotes and backslashes in them.

## 4. Build, check, deliver
```bash
python3 -I <skill-dir>/scripts/build_quiz.py quiz.json "Lecture name Quiz.html"
```
Fix any reported errors and rebuild. Then check that no slide with content was skipped and spot-check a few answers against the source. Send the HTML file to the user with one short line in Arabic: number of questions, number of slides, and anything doubtful or unreadable.

## Reshuffle or update an existing quiz
When the user sends back a quiz HTML and asks to change the option order (غير ترتيب الاختيارات / لخبطها), don't rewrite any question. Run:
```bash
python3 -I <skill-dir>/scripts/update_quiz.py "their quiz.html" "Lecture name Quiz.html"
```
If it prints `FIX expl` lines, those explanations name an old option letter: replace the letter with the option's text in the output file's QUIZ_DATA. Tell the user that saved answers start over, since the letters moved. To give an old quiz the newest features without reordering or losing answers, add `--keep` (saved answers start over).

If an old quiz has no reasons for wrong options (or its explanations are mostly English), run it with `--extract` to get quiz.json, write `why` for every question and fix weak `expl`, then build with `build_quiz.py`. Do every question, in several parts for long quizzes.

Built quizzes already include: a timer (whole quiz in minutes, or seconds per question shown one at a time with previous/next buttons that can be swapped for either hand), grouped review of wrong answers with colours kept, retry of wrong answers, and PDF saving (answer key, the student's solution with red/green, or mistakes only).
