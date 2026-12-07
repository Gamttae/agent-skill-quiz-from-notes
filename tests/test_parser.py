import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from quiz_from_notes.parser import Question, QuizParseError, load_questions, parse_markdown


class TestParseMarkdown(unittest.TestCase):
    def test_basic_question(self):
        qs, title = parse_markdown(
            "# My notes\n\n## What is 2 + 2?\n- [ ] 3\n- [x] 4\n- [ ] 5\n"
        )
        self.assertEqual(title, "My notes")
        self.assertEqual(len(qs), 1)
        self.assertEqual(qs[0].text, "What is 2 + 2?")
        self.assertEqual([o.text for o in qs[0].options], ["3", "4", "5"])
        self.assertEqual(qs[0].correct_index, 1)

    def test_explanation_and_quote_marker(self):
        qs, _ = parse_markdown(
            "## Q?\n- [x] A\n- [ ] B\n> Explanation: Because A.\n"
        )
        self.assertEqual(qs[0].explanation, "Because A.")

    def test_explanation_optional(self):
        qs, _ = parse_markdown("## Q?\n- [x] A\n- [ ] B\n")
        self.assertEqual(qs[0].explanation, "")

    def test_uppercase_x_and_star_bullets(self):
        qs, _ = parse_markdown("## Q?\n* [ ] A\n* [X] B\n")
        self.assertEqual(qs[0].correct_index, 1)

    def test_no_correct_option_errors(self):
        with self.assertRaises(QuizParseError):
            parse_markdown("## Q?\n- [ ] A\n- [ ] B\n")

    def test_two_correct_options_error(self):
        with self.assertRaises(QuizParseError):
            parse_markdown("## Q?\n- [x] A\n- [x] B\n")

    def test_one_option_errors(self):
        with self.assertRaises(QuizParseError):
            parse_markdown("## Q?\n- [x] A\n")

    def test_no_questions_errors(self):
        with self.assertRaises(QuizParseError):
            parse_markdown("# Just a title\n\nSome prose.\n")

    def test_multiple_questions_and_prose_ignored(self):
        qs, _ = parse_markdown(
            "Intro prose.\n\n## First?\n- [x] A\n- [ ] B\n\nSome note.\n\n## Second?\n- [ ] A\n- [x] B\n"
        )
        self.assertEqual([q.text for q in qs], ["First?", "Second?"])

    def test_shuffled_keeps_correct_answer(self):
        import random

        qs, _ = parse_markdown("## Q?\n- [x] A\n- [ ] B\n- [ ] C\n- [ ] D\n")
        shuffled = qs[0].shuffled(random.Random(42))
        self.assertEqual(sorted(o.text for o in shuffled.options), ["A", "B", "C", "D"])
        self.assertEqual(shuffled.options[shuffled.correct_index].text, "A")

    def test_seed_reproducible(self):
        path = os.path.join(os.path.dirname(__file__), "..", "examples", "sample-notes.md")
        qs1, _ = load_questions(path, seed=42)
        qs2, _ = load_questions(path, seed=42)
        self.assertEqual(
            [[o.text for o in q.options] for q in qs1],
            [[o.text for o in q.options] for q in qs2],
        )
        qs3, _ = load_questions(path, seed=7)
        self.assertNotEqual(
            [[o.text for o in q.options] for q in qs1],
            [[o.text for o in q.options] for q in qs3],
        )


if __name__ == "__main__":
    unittest.main()
