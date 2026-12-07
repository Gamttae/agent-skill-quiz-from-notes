"""Parse a Markdown notes file into quiz questions.

Input format (see README.md and examples/sample-notes.md)::

    # My notes

    ## What is 2 + 2?
    - [ ] 3
    - [x] 4
    - [ ] 5
    Explanation: 2 + 2 equals 4.

    ## Which planet is closest to the Sun?
    - [x] Mercury
    - [ ] Venus
    - [ ] Mars

Rules:
- A question starts at a ``##`` (or ``###``) heading. ``#`` is the
  document title and is ignored as a question.
- Options are list items ``- [ ] ...`` / ``- [x] ...`` (``*`` and ``+``
  bullets also work, ``[X]`` counts as correct).
- Exactly one option per question must be marked correct, and a
  question needs at least two options.
- An optional explanation follows the options on a line starting
  with ``Explanation:`` (a leading ``>`` quote marker is allowed).
- Any other line inside a question block is ignored, so notes can
  carry extra prose between questions without breaking the parse.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

__all__ = ["Question", "Option", "parse_markdown", "QuizParseError"]

_HEADING_RE = re.compile(r"^(#{2,6})\s+(.*?)\s*$")
_OPTION_RE = re.compile(r"^\s*[-*+]\s*\[(x|X| )\]\s+(.*?)\s*$")
_EXPLANATION_RE = re.compile(r"^\s*>?\s*Explanation:\s*(.*?)\s*$", re.IGNORECASE)
_TITLE_RE = re.compile(r"^#\s+(.*?)\s*$")


class QuizParseError(ValueError):
    """Raised when the notes file is not a valid quiz."""


@dataclass
class Option:
    text: str
    correct: bool = False


@dataclass
class Question:
    text: str
    options: list[Option] = field(default_factory=list)
    explanation: str = ""

    @property
    def correct_index(self) -> int:
        for i, opt in enumerate(self.options):
            if opt.correct:
                return i
        raise QuizParseError(f"question has no correct option: {self.text!r}")

    def shuffled(self, rng: random.Random) -> "Question":
        """Return a copy with the options shuffled (correct flag follows)."""
        options = list(self.options)
        rng.shuffle(options)
        return Question(text=self.text, options=options, explanation=self.explanation)


def parse_markdown(text: str) -> tuple[list[Question], str | None]:
    """Parse Markdown text.

    Returns ``(questions, title)`` where ``title`` is the first ``#``
    heading, or ``None`` when there is none.
    """
    questions: list[Question] = []
    title: str | None = None
    current: Question | None = None
    current_line = 0

    def finish() -> None:
        nonlocal current
        if current is None:
            return
        if len(current.options) < 2:
            raise QuizParseError(
                f"question needs at least 2 options (line ~{current_line}): "
                f"{current.text!r}"
            )
        correct = sum(1 for o in current.options if o.correct)
        if correct == 0:
            raise QuizParseError(
                f"question has no option marked [x]: {current.text!r}"
            )
        if correct > 1:
            raise QuizParseError(
                f"question has {correct} options marked [x], exactly 1 allowed: "
                f"{current.text!r}"
            )
        questions.append(current)
        current = None

    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.rstrip()
        if not line.strip():
            continue
        title_match = _TITLE_RE.match(line)
        if title_match and title is None and not line.startswith("##"):
            title = title_match.group(1)
            continue
        heading = _HEADING_RE.match(line)
        if heading:
            finish()
            current = Question(text=heading.group(2))
            current_line = lineno
            continue
        if current is None:
            # Prose before the first question: ignored.
            continue
        option = _OPTION_RE.match(line)
        if option:
            current.options.append(
                Option(text=option.group(2), correct=option.group(1).lower() == "x")
            )
            continue
        explanation = _EXPLANATION_RE.match(line)
        if explanation:
            current.explanation = explanation.group(1)
            continue
        # Any other line inside a question block is ignored (extra notes).

    finish()
    if not questions:
        raise QuizParseError(
            "no questions found: use a '## Question?' heading followed by "
            "'- [ ]' / '- [x]' options"
        )
    return questions, title


def load_questions(path: str, seed: int | None = None) -> tuple[list[Question], str | None]:
    """Read a Markdown file and return ``(questions, title)``.

    When ``seed`` is given, options are shuffled deterministically with
    that seed; otherwise they are shuffled with system randomness.
    """
    with open(path, encoding="utf-8") as f:
        text = f.read()
    questions, title = parse_markdown(text)
    rng = random.Random(seed) if seed is not None else random.Random()
    return [q.shuffled(rng) for q in questions], title
