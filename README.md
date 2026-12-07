# agent-skill-quiz-from-notes

A portable agent skill for turning study notes (Markdown) into a
self-contained interactive multiple-choice quiz HTML page: instant
right/wrong feedback, a final score, and a retry button. It works in
Claude Code, Codex, and Gemini CLI as a skill, and in ChatGPT or
Gemini chat as a pasted playbook.

Reading notes is not studying. Answering questions is. This skill
turns a notes file into a quiz you can open in any browser and take
again and again -- no server, no account, no dependencies.

## Install

```bash
git clone https://github.com/Gamttae/agent-skill-quiz-from-notes.git
```

Then copy the directory into your agent's skills folder (same `SKILL.md`
format works in all of them):

| Tool | Skills folder |
| --- | --- |
| Claude Code | `~/.claude/skills/quiz-from-notes` |
| Codex | `~/.codex/skills/quiz-from-notes` |
| Gemini CLI | `~/.gemini/skills/quiz-from-notes` |
| ChatGPT / Gemini chat | paste `SKILL.md` into a Custom GPT's or Gem's instructions, or attach it and say "follow this skill" |

`SKILL.md` at the repo root is the skill; `src/` holds its tool.

## Usage

No Claude needed — the tool is plain Python 3.9+, zero dependencies.

```bash
pip install .
quiz-from-notes notes.md -o quiz.html
quiz-from-notes notes.md -o quiz.html --seed 42 --title "Calculus final"
```

Then open `quiz.html` in a browser (double-click works). Try it with
the bundled example (5 questions):

```bash
quiz-from-notes examples/sample-notes.md -o examples/sample-quiz.html --seed 42
```

## Input format

One question per `##` heading. Options are a checklist; mark exactly
one correct with `[x]`. An `Explanation:` line is optional.

```markdown
# Calculus final

## What is the derivative of x^2?
- [ ] x
- [ ] 2
- [x] 2x
Explanation: By the power rule, d/dx x^2 = 2x.
```

Each question needs at least 2 options and exactly 1 correct one --
otherwise the tool reports an error naming the question. Any other
prose in the file is ignored, so the same file stays readable as
notes.

## What makes a good question

- One fact per question. Two facts means two questions.
- Distractors are common mistakes, not random words.
- The explanation states the rule, not just the answer.
- Options are similar in length and form, so the answer does not
  give itself away.

## Development

Run the tests with `python -m unittest discover -s tests` (22 tests) or pytest (`pip install pytest`). Plain `python -m unittest` finds 0 tests because `tests/` has no `__init__.py`.

```bash
python -m pytest          # 22 tests
```

## License

MIT
