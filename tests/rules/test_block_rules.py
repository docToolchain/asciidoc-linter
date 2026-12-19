# test_block_rules.py - Tests for block rules in BDD style
"""
Tests for all block-related rules including:
- UnterminatedBlockRule: Ensures that all blocks are properly terminated
- BlockSpacingRule: Validates proper spacing around blocks
"""

import unittest
from asciidoc_linter.rules.block_rules import UnterminatedBlockRule, BlockSpacingRule


class TestUnterminatedBlockRule(unittest.TestCase):
    """Tests for UnterminatedBlockRule.
    This rule ensures that all blocks (like listing blocks, example blocks, etc.)
    are properly terminated with their respective end markers.
    """

    def setUp(self):
        """
        Given an UnterminatedBlockRule instance
        """
        self.rule = UnterminatedBlockRule()

    def test_terminated_block(self):
        """
        Given a document with a properly terminated block
        When the unterminated block rule is checked
        Then no findings should be reported
        """
        # Given: A document with a properly terminated block
        content = [
            "Some text",
            "----",
            "This is a listing block",
            "with multiple lines",
            "----",
            "More text",
        ]

        # When: We check each line for unterminated blocks
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: No findings should be reported
        self.assertEqual(
            len(findings), 0, "Properly terminated block should not produce findings"
        )

    def test_unterminated_block(self):
        """
        Given a document with an unterminated block
        When the unterminated block rule is checked
        Then one finding should be reported
        And the finding should point to the block start line
        """
        # Given: A document with an unterminated block
        content = [
            "Some text",
            "----",
            "This is an unterminated block",
            "with no end marker",
            "More text",
        ]

        # When: We check each line for unterminated blocks
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: One finding should be reported
        self.assertEqual(
            len(findings), 1, "Unterminated block should produce one finding"
        )

        # And: The finding should point to the block start line
        self.assertEqual(
            findings[0].line_number,
            2,
            "Finding should point to the line where the block starts",
        )

    def test_multiple_blocks(self):
        """
        Given a document with multiple blocks
        When the unterminated block rule is checked
        Then only unterminated blocks should be reported
        """
        # Given: A document with multiple blocks, one unterminated
        content = [
            "====",
            "Example block",
            "====",
            "",
            "----",
            "Unterminated listing block",
            "",
            "****",
            "Sidebar content",
            "****",
        ]

        # When: We check each line for unterminated blocks
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: Only one finding should be reported
        self.assertEqual(
            len(findings), 1, "Only the unterminated listing block should be reported"
        )


class TestBlockSpacingRule(unittest.TestCase):
    """Tests for BlockSpacingRule.
    This rule ensures that blocks have proper spacing before and after them,
    with some exceptions for headings.
    """

    def setUp(self):
        """
        Given a BlockSpacingRule instance
        """
        self.rule = BlockSpacingRule()

    def test_correct_spacing(self):
        """
        Given a document with correct block spacing
        When the block spacing rule is checked
        Then no findings should be reported
        """
        # Given: A document with proper spacing around blocks
        content = ["Some text", "", "----", "Block content", "----", "", "More text"]

        # When: We check each line for spacing issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: No findings should be reported
        self.assertEqual(
            len(findings), 0, "Properly spaced block should not produce findings"
        )

    def test_missing_space_before(self):
        """
        Given a document with missing space before a block
        When the block spacing rule is checked
        Then one finding should be reported
        And the finding should mention missing preceding space
        """
        # Given: A document with missing space before block
        content = ["Some text", "----", "Block content", "----", "", "More text"]

        # When: We check each line for spacing issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: One finding should be reported
        self.assertEqual(
            len(findings), 1, "Missing space before block should produce one finding"
        )

        # And: The finding should mention missing preceding space
        self.assertTrue(
            "preceded by" in findings[0].message,
            "Finding should mention missing preceding space",
        )

    def test_missing_space_after(self):
        """
        Given a document with missing space after a block
        When the block spacing rule is checked
        Then one finding should be reported
        And the finding should mention missing following space
        """
        # Given: A document with missing space after block
        content = ["Some text", "", "----", "Block content", "----", "More text"]

        # When: We check each line for spacing issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: One finding should be reported
        self.assertEqual(
            len(findings), 1, "Missing space after block should produce one finding"
        )

        # And: The finding should mention missing following space
        self.assertTrue(
            "followed by" in findings[0].message,
            "Finding should mention missing following space",
        )

    def test_heading_exception(self):
        """
        Given a document with blocks adjacent to headings
        When the block spacing rule is checked
        Then no findings should be reported
        Because headings are an exception to the spacing rule
        """
        # Given: A document with blocks adjacent to headings
        content = ["= Heading", "----", "Block content", "----", "= Another Heading"]

        # When: We check each line for spacing issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: No findings should be reported
        self.assertEqual(
            len(findings), 0, "Blocks adjacent to headings should not produce findings"
        )

    def test_comment_and_attribute_at_file_start(self):
        """
        Given a table preceded only by a line comment and an attribute line
        When the block spacing rule is checked
        Then no findings should be reported (issue #64)
        """
        content = ["// generated file", '[cols="1,1"]', "|===", "| a | b", "|==="]
        self.assertEqual(self.rule.check(content), [])

    def test_block_on_first_line(self):
        """
        Given a block that opens on the first line of the file
        When the block spacing rule is checked
        Then no findings should be reported
        """
        content = ["----", "code", "----"]
        self.assertEqual(self.rule.check(content), [])

    def test_attribute_on_first_line(self):
        """
        Given a block whose attribute line is the first line of the file
        When the block spacing rule is checked
        Then no findings should be reported
        """
        content = ["[source,bash]", "----", "code", "----"]
        self.assertEqual(self.rule.check(content), [])

    def test_comment_between_paragraph_and_block(self):
        """
        Given a paragraph, then a line comment directly before a block
        When the block spacing rule is checked
        Then the missing blank line is still reported
        """
        content = ["Some text", "// note", "[source]", "----", "code", "----"]
        findings = self.rule.check(content)
        self.assertEqual(len(findings), 1)
        self.assertIn("preceded by", findings[0].message)

    def test_comment_after_blank_line(self):
        """
        Given a blank line, a line comment and a block
        When the block spacing rule is checked
        Then no findings should be reported
        """
        content = ["Some text", "", "// note", "----", "code", "----"]
        self.assertEqual(self.rule.check(content), [])

    def test_comment_block_delimiter_is_not_a_prefix(self):
        """
        Given text directly followed by a comment block delimiter (////)
        When the block spacing rule is checked
        Then the comment block itself is reported as not preceded by a blank line
        """
        content = ["Some text", "////", "comment", "////"]
        findings = self.rule.check(content)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].position.line, 2)

    def test_preprocessor_directives_around_block(self):
        """
        Given a block wrapped in ifdef/endif, as in the arc42 help blocks
        When the block spacing rule is checked
        Then no findings should be reported (issue #77)
        Because Asciidoctor resolves the directives before it parses blocks
        """
        content = [
            "Some text",
            "",
            "ifdef::arc42help[]",
            '[role="arc42help"]',
            "****",
            "Help text.",
            "****",
            "endif::arc42help[]",
            "",
            "More text",
        ]
        self.assertEqual(self.rule.check(content), [])

    def test_ifeval_and_ifndef_around_block(self):
        """
        Given blocks wrapped in ifndef and ifeval directives
        When the block spacing rule is checked
        Then no findings should be reported (issue #77)
        """
        content = [
            "ifndef::short[]",
            "----",
            "code",
            "----",
            "endif::[]",
            "",
            'ifeval::["{backend}" == "html5"]',
            "====",
            "Example",
            "====",
            "endif::[]",
        ]
        self.assertEqual(self.rule.check(content), [])

    def test_preprocessor_directive_does_not_hide_glued_text(self):
        """
        Given text, a directive and a block without any blank line
        When the block spacing rule is checked
        Then both missing blank lines are still reported
        Because the directive lines vanish and the text touches the block
        """
        content = [
            "Some text",
            "ifdef::showhelp[]",
            "****",
            "Help text.",
            "****",
            "endif::showhelp[]",
            "More text",
        ]
        findings = self.rule.check(content)
        self.assertEqual(
            [(f.position.line, f.message) for f in findings],
            [
                (3, "Block should be preceded by a blank line"),
                (7, "Block should be followed by a blank line"),
            ],
        )

    def test_single_line_conditional_is_content(self):
        """
        Given a single-line conditional with text directly before a block
        When the block spacing rule is checked
        Then the missing blank line is reported
        Because ifdef::attr[text] renders its text
        """
        content = ["ifdef::showhelp[Inline help text]", "----", "code", "----"]
        findings = self.rule.check(content)
        self.assertEqual(len(findings), 1)
        self.assertIn("preceded by", findings[0].message)

    def test_line_comment_after_block(self):
        """
        Given a tagged region that ends directly after a table
        When the block spacing rule is checked
        Then no findings should be reported (issue #77)
        """
        content = [
            "//tag::table[]",
            "|===",
            "| a | b",
            "|===",
            "//end::table[]",
            "",
            "More text",
        ]
        self.assertEqual(self.rule.check(content), [])

    def test_comment_between_block_and_paragraph(self):
        """
        Given a block, a line comment and then a paragraph
        When the block spacing rule is checked
        Then the missing blank line is reported on the paragraph line
        """
        content = ["----", "code", "----", "// note", "Some text"]
        findings = self.rule.check(content)
        self.assertEqual(
            [(f.position.line, f.message, f.context) for f in findings],
            [(5, "Block should be followed by a blank line", "Some text")],
        )

    def test_nested_delimited_blocks(self):
        """
        Given an admonition block directly inside a sidebar block
        When the block spacing rule is checked
        Then no findings should be reported (issue #77)
        """
        content = ["****", "[NOTE]", "====", "Inner block.", "====", "****"]
        self.assertEqual(self.rule.check(content), [])

    def test_nested_block_inside_directives(self):
        """
        Given a nested block wrapped in directives inside its parent
        When the block spacing rule is checked
        Then no findings should be reported (issue #77)
        """
        content = [
            "****",
            "ifdef::showhelp[]",
            "----",
            "code",
            "----",
            "endif::showhelp[]",
            "****",
        ]
        self.assertEqual(self.rule.check(content), [])

    def test_adjacent_blocks_are_still_reported(self):
        """
        Given two sibling blocks without a blank line between them
        When the block spacing rule is checked
        Then both sides of the missing blank line are reported
        Because the second block is not nested in the first
        """
        content = ["****", "a", "****", "----", "b", "----"]
        findings = self.rule.check(content)
        self.assertEqual(
            [(f.position.line, f.message) for f in findings],
            [
                (4, "Block should be followed by a blank line"),
                (4, "Block should be preceded by a blank line"),
            ],
        )

    def test_issue_77_reproduction(self):
        """
        Given the document from issue #77
        When the block spacing rule is checked
        Then no findings should be reported
        """
        content = [
            "= Document",
            "",
            "== Preprocessor conditional around a block",
            "",
            "ifdef::showhelp[]",
            "[NOTE]",
            "====",
            "Help text.",
            "====",
            "endif::showhelp[]",
            "",
            "== Line comment after a block",
            "",
            "//tag::table[]",
            "|===",
            "| a | b",
            "|===",
            "//end::table[]",
            "",
            "== Nested delimited blocks",
            "",
            "****",
            "[NOTE]",
            "====",
            "Inner block.",
            "====",
            "****",
        ]
        self.assertEqual(self.rule.check(content), [])

    def test_block_attached_to_list_item(self):
        """
        Given a block attached to a list item with a list continuation (+)
        And the next list item directly after the block
        When the block spacing rule is checked
        Then no findings should be reported (issue #81)
        Because a blank line before the block would detach it from the item
        """
        content = [
            "= Doc",
            "",
            ". Create a file:",
            "+",
            "....",
            "= Title",
            "....",
            ". Run the tool.",
        ]
        self.assertEqual(self.rule.check(content), [])

    def test_attached_block_followed_by_continuation(self):
        """
        Given an attached block with an attribute line
        And another list continuation directly after the block
        When the block spacing rule is checked
        Then no findings should be reported (issue #81)
        """
        content = [
            "* Item",
            "+",
            "[source,bash]",
            "----",
            "ls",
            "----",
            "+",
            "More text for the same item.",
            "* Next item",
        ]
        self.assertEqual(self.rule.check(content), [])

    def test_attached_block_followed_by_description_term(self):
        """
        Given a block attached to a description-list entry
        And the next term directly after the block
        When the block spacing rule is checked
        Then no findings should be reported (issue #81)
        """
        content = ["First::", "+", "----", "code", "----", "Second:: Text"]
        self.assertEqual(self.rule.check(content), [])

    def test_paragraph_after_attached_block_is_still_reported(self):
        """
        Given an attached block directly followed by paragraph text
        When the block spacing rule is checked
        Then the missing blank line after the block is reported
        """
        content = ["* Item", "+", "----", "code", "----", "Some text"]
        findings = self.rule.check(content)
        self.assertEqual(
            [(f.position.line, f.message) for f in findings],
            [(6, "Block should be followed by a blank line")],
        )

    def test_list_item_after_unattached_block_is_still_reported(self):
        """
        Given a block that is not attached to a list item
        And a list item directly after the block
        When the block spacing rule is checked
        Then the missing blank line after the block is reported
        """
        content = ["Some text", "", "----", "code", "----", "* Item"]
        findings = self.rule.check(content)
        self.assertEqual(
            [(f.position.line, f.message) for f in findings],
            [(6, "Block should be followed by a blank line")],
        )


if __name__ == "__main__":
    unittest.main()
