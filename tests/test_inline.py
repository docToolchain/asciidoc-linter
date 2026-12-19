# test_inline.py - Tests for the shared inline-context helpers
"""
Tests for the shared helpers that locate inline text Asciidoctor does not
read as markup. Rules use them to skip macros inside passthroughs (issue #79).
"""

import unittest

from asciidoc_linter.inline import find_passthrough_spans, is_inside


def passthrough_texts(line):
    """Return the text of every passthrough found in ``line``."""
    return [line[start:end] for start, end in find_passthrough_spans(line)]


class TestFindPassthroughSpans(unittest.TestCase):
    """Tests for find_passthrough_spans."""

    def test_pass_macro(self):
        """pass:[...] ends at the first bracket that is not escaped."""
        line = r"a pass:[image:x.png[alt\]] b pass:q[*c*] d"
        self.assertEqual(
            passthrough_texts(line), [r"pass:[image:x.png[alt\]]", "pass:q[*c*]"]
        )

    def test_plus_passthroughs(self):
        """+text+, ++text++ and +++text+++ each form one passthrough."""
        line = "a +b c+ d ++e++ f +++g+++ h"
        self.assertEqual(passthrough_texts(line), ["+b c+", "++e++", "+++g+++"])

    def test_literal_monospace(self):
        """`+text+` is a passthrough between backticks."""
        line = "Write `+image:x.png[]+` to show the macro."
        self.assertEqual(passthrough_texts(line), ["+image:x.png[]+"])

    def test_dollar_passthrough(self):
        """$$text$$ is the legacy passthrough."""
        self.assertEqual(passthrough_texts("a $$b$$ c"), ["$$b$$"])

    def test_plus_signs_in_prose(self):
        """A plus sign next to a word or a space does not open a passthrough."""
        for line in ("1+2+3", "a + b + c", "Press Ctrl+C", "x `a+b` y", ""):
            with self.subTest(line=line):
                self.assertEqual(find_passthrough_spans(line), [])


class TestIsInside(unittest.TestCase):
    """Tests for is_inside."""

    def test_index_inside_and_outside(self):
        """A span covers its start and excludes its end."""
        spans = [(2, 5), (9, 12)]
        self.assertEqual(
            [is_inside(index, spans) for index in (1, 2, 4, 5, 9, 12)],
            [False, True, True, False, True, False],
        )

    def test_no_spans(self):
        self.assertFalse(is_inside(0, []))


if __name__ == "__main__":
    unittest.main()
