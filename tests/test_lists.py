# test_lists.py - Tests for the shared list-line helpers
"""
Tests for the shared helpers that recognise AsciiDoc list lines. Rules use
them to tell a description-list term from a list item (issue #80).
"""

import unittest

from asciidoc_linter.lists import is_description_list_term


class TestIsDescriptionListTerm(unittest.TestCase):
    """Tests for is_description_list_term."""

    def test_term_with_each_delimiter(self):
        """A term ends with ::, :::, :::: or ;;, with or without a description."""
        for line in ("Term::", "Term:::", "Term::::", "Term;;", "Term:: Description"):
            with self.subTest(line=line):
                self.assertTrue(is_description_list_term(line))

    def test_term_starting_with_marker_character(self):
        """A term may start with *, - or . without being a list item (#80)."""
        for line in (
            "*a. The writer cancels:::",
            "-v:: Verbose output",
            "--help:: Show help",
            "  .gitignore:: Ignored paths",
        ):
            with self.subTest(line=line):
                self.assertTrue(is_description_list_term(line))

    def test_delimiter_needs_space_or_line_end(self):
        """Colons inside a word or a single colon do not make a term."""
        for line in (
            "std::vector is a type",
            "See http://example.com",
            "Note: see below",
            "*Item without space",
            "",
        ):
            with self.subTest(line=line):
                self.assertFalse(is_description_list_term(line))

    def test_line_comment_is_not_a_term(self):
        """A line comment is skipped before lists are parsed."""
        self.assertFalse(is_description_list_term("// TODO:: later"))


if __name__ == "__main__":
    unittest.main()
