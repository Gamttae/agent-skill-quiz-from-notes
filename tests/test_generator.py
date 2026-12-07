import html as html_lib
import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from quiz_from_notes.generator import quiz_data, render_html
from quiz_from_notes.parser import parse_markdown


SAMPLE = """# Sample
## What is 2 + 2?
- [ ] 3
- [x] 4
- [ ] 5
Explanation: 2 + 2 equals 4.

## Which planet is closest to the Sun?
- [x] Mercury
- [ ] Venus
"""


class TestGenerator(unittest.TestCase):
    def setUp(self):
        self.questions, _ = parse_markdown(SAMPLE)
        self.html = render_html(self.questions, title="Sample Quiz")

    def test_question_count_in_page(self):
        self.assertIn("2 questions", self.html)
        data = quiz_data(self.questions)
        self.assertEqual(len(data["questions"]), 2)

    def test_all_options_present(self):
        for text in ["3", "4", "5", "Mercury", "Venus"]:
            self.assertIn(text, self.html)

    def test_correct_flags_survive(self):
        data = quiz_data(self.questions)
        self.assertEqual(
            [o["text"] for o in data["questions"][0]["options"] if o["correct"]],
            ["4"],
        )

    def test_explanation_embedded(self):
        self.assertIn("2 + 2 equals 4", self.html)

    def test_single_file_no_external_refs(self):
        self.assertNotIn("<link", self.html)
        self.assertNotIn('src="http', self.html)
        self.assertNotIn('href="http', self.html)

    def test_title_escaped(self):
        out = render_html(self.questions, title='<b>Quiz</b> & "Test"')
        self.assertNotIn("<b>Quiz</b>", out)
        self.assertIn(html_lib.escape('<b>Quiz</b> & "Test"'), out)

    def test_embedded_json_parses(self):
        m = re.search(
            r'<script type="application/json" id="quiz-data">(.*?)</script>',
            self.html,
            re.DOTALL,
        )
        self.assertIsNotNone(m)
        data = json.loads(m.group(1))
        self.assertEqual(len(data["questions"]), 2)

    def test_interactive_elements_present(self):
        for token in ["id=\"next\"", "Retry quiz", "See results", "id=\"options\""]:
            self.assertIn(token, self.html)


if __name__ == "__main__":
    unittest.main()
