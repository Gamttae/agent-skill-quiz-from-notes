"""Render questions as a single self-contained quiz HTML page.

The output has no external dependencies: CSS and JavaScript are inline
and the questions are embedded as JSON. Open the file in any browser —
no server is needed.
"""
from __future__ import annotations

import html
import json

from .parser import Question

_CSS = """
* { box-sizing: border-box; }
body { margin: 0; background: #f4f1ea; color: #1e2430;
  font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
.wrap { max-width: 640px; margin: 0 auto; padding: 32px 16px 64px; }
h1 { font-size: 26px; margin: 0 0 4px; }
.sub { color: #5b6472; margin: 0 0 24px; }
.card { background: #fff; border: 1px solid #d9d4c7; border-radius: 12px;
  padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,.06); }
.progress { color: #5b6472; font-size: 14px; margin-bottom: 8px; }
.q { font-size: 20px; margin: 0 0 16px; line-height: 1.4; }
.opt { display: block; width: 100%; text-align: left; margin: 8px 0;
  padding: 12px 14px; font: inherit; font-size: 16px; background: #f8f7f3;
  border: 2px solid #d9d4c7; border-radius: 8px; cursor: pointer; }
.opt:hover:not(:disabled) { border-color: #4a7dd6; }
.opt:disabled { cursor: default; }
.opt.correct { background: #dcf2e3; border-color: #2e9e5b; }
.opt.wrong { background: #fbe3e1; border-color: #d64541; }
.explain { display: none; margin-top: 16px; padding: 12px 14px;
  background: #eef4fb; border-left: 4px solid #4a7dd6; border-radius: 4px; }
.explain.show { display: block; }
.feedback { font-weight: 700; margin-top: 16px; }
.feedback.good { color: #2e7d4f; }
.feedback.bad { color: #c0392b; }
.btn { margin-top: 20px; padding: 10px 18px; font: inherit; font-size: 16px;
  color: #fff; background: #2f5fb3; border: 0; border-radius: 8px; cursor: pointer; }
.btn:hover { background: #274e93; }
.score { font-size: 40px; font-weight: 800; margin: 8px 0; }
"""

_JS = """
const DATA = JSON.parse(document.getElementById('quiz-data').textContent);
let idx = 0, score = 0, answered = false;

function el(id) { return document.getElementById(id); }

function render() {
  answered = false;
  const q = DATA.questions[idx];
  el('progress').textContent = 'Question ' + (idx + 1) + ' of ' + DATA.questions.length
    + '  ·  Score ' + score;
  el('question').textContent = q.text;
  el('feedback').textContent = '';
  el('feedback').className = 'feedback';
  const ex = el('explanation');
  ex.classList.remove('show');
  ex.textContent = '';
  el('next').style.display = 'none';
  const box = el('options');
  box.innerHTML = '';
  q.options.forEach(function (opt, i) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'opt';
    b.textContent = opt.text;
    b.addEventListener('click', function () { answer(i, b); });
    box.appendChild(b);
  });
}

function answer(i, btn) {
  if (answered) return;
  answered = true;
  const q = DATA.questions[idx];
  const buttons = document.querySelectorAll('.opt');
  buttons.forEach(function (b, j) {
    b.disabled = true;
    if (q.options[j].correct) b.classList.add('correct');
  });
  const fb = el('feedback');
  if (q.options[i].correct) {
    score++;
    fb.textContent = 'Correct!';
    fb.classList.add('good');
  } else {
    btn.classList.add('wrong');
    fb.textContent = 'Wrong — the correct answer is highlighted.';
    fb.classList.add('bad');
  }
  if (q.explanation) {
    const ex = el('explanation');
    ex.textContent = q.explanation;
    ex.classList.add('show');
  }
  el('progress').textContent = 'Question ' + (idx + 1) + ' of ' + DATA.questions.length
    + '  ·  Score ' + score;
  const next = el('next');
  next.textContent = idx + 1 < DATA.questions.length ? 'Next question' : 'See results';
  next.style.display = 'inline-block';
}

function next() {
  idx++;
  if (idx < DATA.questions.length) { render(); return; }
  const total = DATA.questions.length;
  const pct = Math.round(100 * score / total);
  el('card').innerHTML =
    '<h2 class="q">Done!</h2>'
    + '<div class="score">' + score + ' / ' + total + '</div>'
    + '<p>' + pct + '% correct.</p>'
    + '<p>' + (pct === 100 ? 'Perfect — nice work.'
        : pct >= 70 ? 'Solid. Review the ones you missed and try again.'
        : 'Keep going — retry and see if the score climbs.') + '</p>'
    + '<button type="button" class="btn" id="retry">Retry quiz</button>';
  document.getElementById('retry').addEventListener('click', function () {
    location.reload();
  });
}

document.getElementById('next').addEventListener('click', next);
render();
"""


def quiz_data(questions: list[Question]) -> dict:
    return {
        "questions": [
            {
                "text": q.text,
                "options": [{"text": o.text, "correct": o.correct} for o in q.options],
                "explanation": q.explanation,
            }
            for q in questions
        ]
    }


def render_html(questions: list[Question], title: str = "Quiz") -> str:
    """Render the full self-contained HTML page for ``questions``."""
    data_json = json.dumps(quiz_data(questions), ensure_ascii=False)
    safe_title = html.escape(title)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{safe_title}</title>
<style>{_CSS}</style>
</head>
<body>
<main class="wrap">
  <h1>{safe_title}</h1>
  <p class="sub">{len(questions)} questions &middot; click an answer for instant feedback.</p>
  <div class="card" id="card">
    <div class="progress" id="progress"></div>
    <h2 class="q" id="question"></h2>
    <div id="options"></div>
    <div class="feedback" id="feedback"></div>
    <div class="explain" id="explanation"></div>
    <button type="button" class="btn" id="next" style="display:none">Next question</button>
  </div>
</main>
<script type="application/json" id="quiz-data">{data_json}</script>
<script>{_JS}</script>
</body>
</html>
"""
