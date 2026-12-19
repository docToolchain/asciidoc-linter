# test_image_rules.py - Tests for image rules in BDD style
"""
Tests for all image-related rules including:
- ImageAttributesRule: Validates image attributes and file existence
  - Checks for alt text presence and quality
  - Validates image file existence
  - Checks for required attributes in block images
  - Handles external URLs differently
"""

import unittest
from pathlib import Path
from asciidoc_linter.rules.image_rules import ImageAttributesRule


class TestImageAttributesRule(unittest.TestCase):
    """Tests for ImageAttributesRule.
    This rule ensures that images have proper attributes and exist in the filesystem.
    """

    def setUp(self):
        """
        Given an ImageAttributesRule instance
        """
        self.rule = ImageAttributesRule()

    def test_inline_image_without_alt(self):
        """
        Given a document with an inline image without alt text
        When the image attributes rule is checked
        Then two findings should be reported
        And one finding should be about missing alt text
        And one finding should be about the missing file
        """
        # Given: A document with an inline image without alt text
        content = ["Here is an image:test.png[] without alt text."]

        # When: We check the line for image issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: Two findings should be reported
        self.assertEqual(
            len(findings), 2, "Should report both missing alt text and file not found"
        )

        # And: One finding should be about missing alt text
        self.assertTrue(
            any("Missing alt text" in f.message for f in findings),
            "Should report missing alt text",
        )

    def test_inline_image_with_alt(self):
        """
        Given a document with an inline image with alt text
        When the image attributes rule is checked
        Then only one finding should be reported
        And the finding should be about the missing file
        """
        # Given: A document with an inline image with alt text
        content = [
            "Here is an image:test.png[A good description of the image] with alt text."
        ]

        # When: We check the line for image issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: Only one finding should be reported
        self.assertEqual(len(findings), 1, "Should only report file not found")

    def test_block_image_complete(self):
        """
        Given a document with a complete block image
        When the image attributes rule is checked
        Then only one finding should be reported
        And the finding should be about the missing file
        """
        # Given: A document with a complete block image
        content = ["image::test.png[Alt text for image, title=Image Title, width=500]"]

        # When: We check the line for image issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: Only one finding should be reported
        self.assertEqual(
            len(findings),
            1,
            "Should only report file not found for complete block image",
        )

    def test_block_image_missing_attributes(self):
        """
        Given a document with a block image missing attributes
        When the image attributes rule is checked
        Then three findings should be reported
        And findings should include missing alt text, title, size, and file
        """
        # Given: A document with a block image missing attributes
        content = ["image::test.png[]"]

        # When: We check the line for image issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: Three findings should be reported
        self.assertEqual(
            len(findings),
            3,
            "Should report missing alt, title, size and file not found",
        )

    def test_short_alt_text(self):
        """
        Given a document with an image having too short alt text
        When the image attributes rule is checked
        Then a finding about short alt text should be reported
        """
        # Given: A document with an image having short alt text
        content = ["image:test.png[img]"]

        # When: We check the line for image issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: A finding about short alt text should be reported
        self.assertTrue(
            any("Alt text too short" in f.message for f in findings),
            "Should report alt text being too short",
        )

    def test_external_url(self):
        """
        Given a document with an external image URL
        When the image attributes rule is checked
        Then no findings should be reported
        Because external URLs are not checked for existence
        """
        # Given: A document with an external image URL
        content = ["image:https://example.com/test.png[External image]"]

        # When: We check the line for image issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: No findings should be reported
        self.assertEqual(
            len(findings), 0, "External URLs should not be checked for existence"
        )

    def test_multiple_images_per_line(self):
        """
        Given a document with multiple images in one line
        When the image attributes rule is checked
        Then appropriate findings should be reported for each image
        """
        # Given: A document with multiple images in one line
        content = [
            "Here are two images: image:test1.png[] and image:test2.png[Good alt text]"
        ]

        # When: We check the line for image issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: Three findings should be reported
        self.assertEqual(
            len(findings),
            3,
            "Should report missing alt + not found for first image and not found for second",
        )

    def test_attribute_parsing(self):
        """
        Given a document with complex image attributes
        When the image attributes rule is checked
        Then only the missing file should be reported
        And complex attributes should be parsed correctly
        """
        # Given: A document with complex image attributes
        content = [
            'image::test.png[Alt text, title="Complex, title with, commas", width=500]'
        ]

        # When: We check the line for image issues
        findings = []
        for i, line in enumerate(content):
            findings.extend(self.rule.check_line(line, i, content))

        # Then: Only one finding should be reported
        self.assertEqual(
            len(findings),
            1,
            "Should only report file not found for image with complex attributes",
        )

    def test_valid_local_image(self):
        """
        Given a document with a reference to an existing local image
        And the image file exists
        When the image attributes rule is checked
        Then no findings should be reported
        """
        # Given: A temporary test image file
        test_image = Path("test_image.png")
        test_image.touch()

        try:
            # And: A document referencing the existing image
            content = [
                'image::test_image.png[Valid test image, title="Test Image", width=500]'
            ]

            # When: We check the line for image issues
            findings = []
            for i, line in enumerate(content):
                findings.extend(self.rule.check_line(line, i, content))

            # Then: No findings should be reported
            self.assertEqual(
                len(findings),
                0,
                "Valid local image with proper attributes should not produce findings",
            )
        finally:
            # Clean up: Remove the temporary test image
            test_image.unlink()

    def test_image_word_in_inline_code_and_prose(self):
        """
        Given a line that mentions the macro name and uses "image:" in prose
        When the image attributes rule is checked
        Then no findings should be reported (issue #79)
        Because an inline image needs a target and an attribute list
        """
        content = ["The macro `image:` takes a target. One image: 18 ms."]
        self.assertEqual(self.rule.check(content), [])

    def test_macro_without_attribute_list_is_text(self):
        """
        Given an image target without the square brackets
        When the image attributes rule is checked
        Then no findings should be reported (issue #79)
        Because Asciidoctor renders image:target without [] as plain text
        """
        content = ["See image:diagram.png for details, or image: [note] here."]
        self.assertEqual(self.rule.check(content), [])

    def test_block_form_inside_a_line_is_text(self):
        """
        Given the block image macro quoted in the middle of a line
        When the image attributes rule is checked
        Then no findings should be reported (issue #79)
        Because the target of an inline image cannot start with a colon
        """
        content = ["Use `image::diagram.png[Diagram]` for a block image."]
        self.assertEqual(self.rule.check(content), [])

    def test_macro_in_passthrough_is_literal(self):
        """
        Given an inline image macro inside a passthrough
        When the image attributes rule is checked
        Then no findings should be reported (issue #79)
        Because Asciidoctor renders the passthrough content as typed
        """
        for line in (
            "Write `+image:icon.png[]+` in the text.",
            "Write +image:icon.png[]+ in the text.",
            "Write ++image:icon.png[]++ in the text.",
            "Write +++image:icon.png[]+++ in the text.",
            r"Write pass:[image:icon.png[\]] in the text.",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.rule.check([line]), [])

    def test_escaped_macro_is_literal(self):
        """
        Given an inline image macro escaped with a backslash
        When the image attributes rule is checked
        Then no findings should be reported (issue #79)
        """
        content = [r"Write \image:icon.png[] in the text."]
        self.assertEqual(self.rule.check(content), [])

    def test_macro_in_plain_inline_code_is_still_an_image(self):
        """
        Given an inline image macro between plain backticks
        When the image attributes rule is checked
        Then the image is checked like any other
        Because Asciidoctor substitutes macros inside `...`; only `+...+`
        keeps them literal
        """
        content = ["The code `image:icon.png[]` renders the image."]
        findings = self.rule.check(content)
        self.assertEqual(
            sorted(f.message for f in findings),
            [
                "Image file not found: icon.png",
                "Missing alt text for inline image: icon.png",
            ],
        )

    def test_image_next_to_passthrough_is_checked(self):
        """
        Given a quoted macro and a real inline image on the same line
        When the image attributes rule is checked
        Then only the real image is reported
        """
        content = ["`+image:a.png[]+` shows image:b.png[A real picture] inline."]
        findings = self.rule.check(content)
        self.assertEqual([f.message for f in findings], ["Image file not found: b.png"])


if __name__ == "__main__":
    unittest.main()
