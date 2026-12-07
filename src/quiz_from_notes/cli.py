"""Command-line interface for quiz-from-notes.

Usage:
    quiz-from-notes notes.md -o quiz.html [--seed 42] [--title "Calculus final"]
"""
from __future__ import annotations

import argparse
import sys

from .generator import render_html
from .parser import QuizParseError, load_questions


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="quiz-from-notes",
        description="Turn Markdown study notes into a self-contained quiz HTML page.",
    )
    p.add_argument("notes", help="Markdown notes file (see README.md for the format)")
    p.add_argument("-o", "--output", required=True, help="output HTML file, e.g. quiz.html")
    p.add_argument("--seed", type=int, default=None,
                   help="shuffle options deterministically with this seed")
    p.add_argument("--title", default=None,
                   help="quiz title (default: the first '# ...' heading, else 'Quiz')")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        questions, doc_title = load_questions(args.notes, seed=args.seed)
    except QuizParseError as e:
        print(f"quiz-from-notes: error: {e}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"quiz-from-notes: error: cannot read {args.notes}: {e}", file=sys.stderr)
        return 2
    title = args.title or doc_title or "Quiz"
    html = render_html(questions, title=title)
    try:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(html)
    except OSError as e:
        print(f"quiz-from-notes: error: cannot write {args.output}: {e}", file=sys.stderr)
        return 2
    print(f"{len(questions)} questions -> {args.output} ({len(html)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
