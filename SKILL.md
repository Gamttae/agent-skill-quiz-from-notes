---
name: quiz-from-notes
description: "Turn study notes (Markdown) into a self-contained interactive multiple-choice quiz HTML page: instant right/wrong feedback, a final score, and a retry button. Works in Claude Code, Codex, and Gemini CLI as a skill, and in ChatGPT or Gemini chat as a pasted playbook. Use when studying for an exam, when notes need to become practice questions, or when a quiz page is needed with no server and no dependencies."
---

# Quiz from notes

Reading notes is not studying. Answering questions is. This skill turns
a Markdown notes file into a quiz you can open in any browser and take
again and again -- no server, no account, no dependencies.

## When to use it

- An exam is coming and the notes exist but the practice questions do
  not.
- A set of notes needs to become a self-test.
- A teacher or a study group wants a quiz page to share as one file.

## The question format

One question per `##` heading. Options are a checklist; mark exactly
one correct with `[x]`. An `Explanation:` line is optional.

```markdown
# Calculus final

## What is the derivative of x^2?
- [ ] x
- [ ] 2
- [x] 2x
Explanation: By the power rule, d/dx x^2 = 2x.

## Which planet is closest to the Sun?
- [x] Mercury
- [ ] Venus
- [ ] Mars
```

Rules:

- `#` is the document title (used as the quiz title unless `--title`
  is given). Questions start at `##` (or `###`) headings.
- Options are `- [ ]` / `- [x]` items (`*` and `+` bullets also work;
  `[X]` counts as correct). Each question needs at least 2 options
  and exactly 1 correct one -- otherwise the tool reports an error
  naming the question.
- An optional explanation follows the options on a line starting
  with `Explanation:` (a leading `>` quote marker is allowed).
- Any other prose inside or between questions is ignored, so the
  same file can stay readable as notes.

## How to write good questions

- **One fact per question.** If a question needs two facts to answer,
  split it into two.
- **Distractors are common mistakes, not random words.** The best
  wrong option is the answer someone gets by making the usual error
  (forgetting the chain rule, mixing up the sign, using the wrong
  formula). A distractor nobody would pick teaches nothing.
- **The explanation states the rule, not just the answer.** "By the
  power rule, d/dx x^2 = 2x" teaches; "The answer is 2x" does not.
- **Keep options similar in length and form.** A correct answer that
  is obviously longer or more detailed than the rest gives itself
  away.
- **Cover the notes, not the trivia.** Every question should map to
  something the notes actually say. If the notes do not contain the
  answer, the question does not belong in the quiz.

## Workflow

### 1. Write the questions

Write them in the notes file itself, in the format above. Draft the
questions from the notes, not from memory: open the notes, pick one
fact, and write the question around it.

### 2. Build the quiz

```bash
pip install .
quiz-from-notes notes.md -o quiz.html
quiz-from-notes notes.md -o quiz.html --seed 42 --title "Calculus final"
```

`--seed` shuffles the options deterministically; a different seed
gives a different order, so retakes stay honest.

### 3. Verify

- The tool reports the question count. Check it against the number
  of `##` headings you wrote -- a mismatch means a question was
  skipped or malformed.
- Open `quiz.html` in a browser (double-click works) and answer one
  question right and one wrong: the feedback and the final score
  must both appear.
- The file is self-contained: no network, no external scripts. It
  works offline and from a shared drive.

### 4. Study with it

Take the quiz, read the explanations for every miss, then retake it
with a new seed. When a question is always answered right, it has
done its job -- replace it with one from a weaker topic.

## The tool

- `src/quiz_from_notes/` -- stdlib-only Python package: `parser.py`
  (Markdown to questions), `generator.py` (questions to HTML),
  `cli.py` (command line). Install with `pip install .`, then run
  `quiz-from-notes`.
- `examples/sample-notes.md` -- 5-question example; build it with
  `quiz-from-notes examples/sample-notes.md -o examples/sample-quiz.html --seed 42`.

Tests live in `tests/` and use pytest (22 tests).

## Using this skill outside Claude Code

The skill is plain Markdown plus a small Python package, so it works
anywhere:

- **Claude Code:** copy this directory to `~/.claude/skills/quiz-from-notes/`
- **Codex:** copy it to `~/.codex/skills/quiz-from-notes/`
- **Gemini CLI:** copy it to `~/.gemini/skills/quiz-from-notes/`
- **ChatGPT / Gemini chat:** paste this file into a Custom GPT's or a
  Gem's instructions (or attach it and say "follow this skill"), then
  run the commands in a terminal. The quiz itself needs no AI at all
  -- only the questions do.

## Example: the final this skill was built for

A calculus final (16.3-16.9, vector calculus) with a practice quiz
built the same way: twelve multiple-choice questions with options to
choose from and explanations to check right away, made to be used the
day before the exam for the parts that were still shaky.
