# whitespace_rules.py - Rules for checking whitespace in AsciiDoc files

from typing import List, Union
from .base import Rule, Finding, Severity, Position
from ..blocks import find_code_block_content_lines
from ..lists import is_description_list_term


class WhitespaceRule(Rule):
    """Rule to check for proper whitespace usage."""

    id = "WS001"
    name = "Whitespace Check"
    description = "Checks for proper whitespace usage"
    severity = Severity.WARNING

    def __init__(self):
        super().__init__()
        self.consecutive_empty_lines = 0
        self.enabled = True

    def check(self, document: List[Union[str, object]]) -> List[Finding]:
        """Check the entire document for whitespace issues."""
        if not self.enabled:
            return []
        findings = []
        # Content inside verbatim blocks (----, ...., ++++) is example/source
        # text, not real AsciiDoc structure, so it must not be linted (#52, #54).
        code_block_lines = find_code_block_content_lines(document)
        self.consecutive_empty_lines = 0
        for line_number, line in enumerate(document):
            if line_number in code_block_lines:
                continue
            findings.extend(self.check_line(line, line_number, document))
        return findings

    def get_line_content(self, line: Union[str, object]) -> str:
        """Extract the content from a line object or return the line if it's a string."""
        if hasattr(line, "content"):
            return line.content
        return str(line)

    def _is_bold_syntax(self, stripped: str) -> bool:
        """Check if a line starting with * is bold syntax rather than a list marker.

        Bold syntax: *text* or **text** where the text is wrapped in
        matching asterisks. A list marker would be * followed by a space
        and then text (e.g., '* item').
        """
        # Count leading asterisks
        marker_count = 0
        for char in stripped:
            if char == "*":
                marker_count += 1
            else:
                break

        # Check if the remaining text (after leading asterisks) contains
        # a closing set of asterisks, indicating bold formatting
        rest = stripped[marker_count:]
        if rest and "*" in rest:
            # Check for closing asterisks (at least marker_count of them)
            # Bold text ends with matching asterisks: *word* or **word**
            closing_marker = "*" * marker_count
            if closing_marker in rest:
                return True

        return False

    def _is_document_title(
        self, level: int, line_number: int, context: List[Union[str, object]]
    ) -> bool:
        """True for a level-0 title (= Title) that opens the document header.

        Only blank lines, line comments and attribute entries may precede it.
        """
        if level != 1:
            return False
        for previous in context[:line_number]:
            stripped = self.get_line_content(previous).strip()
            is_comment = stripped.startswith("//") and not stripped.startswith("///")
            is_attribute_entry = stripped.startswith(":")
            if stripped and not (is_comment or is_attribute_entry):
                return False
        return True

    def check_line(
        self,
        line: Union[str, object],
        line_number: int,
        context: List[Union[str, object]],
    ) -> List[Finding]:
        findings = []
        line_content = self.get_line_content(line)

        # Check for multiple consecutive empty lines
        if not line_content.strip():
            self.consecutive_empty_lines += 1
            if self.consecutive_empty_lines > 2:
                findings.append(
                    Finding(
                        rule_id=self.id,
                        position=Position(line=line_number + 1),
                        message="Too many consecutive empty lines",
                        severity=self.severity,
                        context=line_content,
                    )
                )
        else:
            self.consecutive_empty_lines = 0

        # Check for proper list marker spacing
        stripped = line_content.lstrip()
        if stripped.startswith(("*", "-", ".")):
            # Skip block delimiters (----, ****, ....)
            if stripped.rstrip() in ("----", "****", "....") or (
                len(stripped) >= 4
                and stripped.rstrip() == stripped[0] * len(stripped.rstrip())
            ):
                pass  # Block delimiter, not a list marker
            else:
                # Count consecutive markers for nested lists (**, ***, etc.)
                marker = stripped[0]
                marker_count = 0
                for char in stripped:
                    if char == marker:
                        marker_count += 1
                    else:
                        break
                content = stripped[marker_count:]

                if content and not content.startswith(" "):
                    # For asterisk markers, check if this is bold syntax
                    # Bold: *text* or **text** (has closing asterisks)
                    if marker == "*" and self._is_bold_syntax(stripped):
                        pass  # Bold formatting, not a list marker
                    elif marker == "." and marker_count == 1:
                        pass  # Block title syntax (.Title), not a list marker
                    elif is_description_list_term(line_content):
                        pass  # Description-list term (-v::), not a list item (#80)
                    else:
                        findings.append(
                            Finding(
                                rule_id=self.id,
                                position=Position(line=line_number + 1),
                                message=f"Missing space after the marker '{marker * marker_count}'",
                                severity=self.severity,
                                context=line_content,
                            )
                        )

        # Check for trailing whitespace
        if line_content.rstrip() != line_content:
            findings.append(
                Finding(
                    rule_id=self.id,
                    position=Position(line=line_number + 1),
                    message="Line contains trailing whitespace",
                    severity=self.severity,
                    context=line_content,
                )
            )

        # Check for tabs
        if "\t" in line_content:
            findings.append(
                Finding(
                    rule_id=self.id,
                    position=Position(line=line_number + 1),
                    message="Line contains tabs (use spaces instead)",
                    severity=self.severity,
                    context=line_content,
                )
            )

        # Check for proper section title spacing
        if line_content.startswith("="):
            # Count leading = characters
            level = 0
            for char in line_content:
                if char != "=":
                    break
                level += 1

            # Skip block delimiters (====) - they have only = characters
            rest = line_content[level:]
            is_section_title = rest.startswith(" ") and rest.strip()

            if is_section_title:
                # The document title opens the header: comments and attribute
                # entries may precede it, and author, revision and attribute
                # lines must directly follow it (#55).
                is_document_title = self._is_document_title(level, line_number, context)

                # Check for blank line before section title (except for first line)
                if line_number > 0 and not is_document_title:
                    prev_content = self.get_line_content(context[line_number - 1])
                    prev_content_stripped = prev_content.strip()
                    if prev_content_stripped and not prev_content_stripped.startswith(
                        "["
                    ):
                        findings.append(
                            Finding(
                                rule_id=self.id,
                                position=Position(line=line_number + 1),
                                message="Section title should be preceded by a blank line",
                                severity=self.severity,
                                context=line_content,
                            )
                        )

                # Check for blank line after section title (except for last line)
                if line_number < len(context) - 1 and not is_document_title:
                    next_content = self.get_line_content(context[line_number + 1])
                    stripped_next_content = next_content.strip()
                    if stripped_next_content and not stripped_next_content.startswith(
                        ":"
                    ):
                        findings.append(
                            Finding(
                                rule_id=self.id,
                                position=Position(line=line_number + 1),
                                message="Section title should be followed by a blank line",
                                severity=self.severity,
                                context=line_content,
                            )
                        )
            elif len(line_content) > level and line_content[level] != " ":
                # Not a block delimiter and missing space - report error
                # But skip if it's a block delimiter (only = characters)
                if rest.strip():  # Has non-whitespace content after =
                    findings.append(
                        Finding(
                            rule_id=self.id,
                            position=Position(line=line_number + 1),
                            message=f"Missing space after {'=' * level}",
                            severity=self.severity,
                            context=line_content,
                        )
                    )

        # Check for proper admonition block spacing
        admonition_markers = ["NOTE:", "TIP:", "IMPORTANT:", "WARNING:", "CAUTION:"]
        if any(
            line_content.strip().startswith(marker) for marker in admonition_markers
        ):
            if line_number > 0:
                prev_content = self.get_line_content(context[line_number - 1])
                if prev_content.strip():
                    findings.append(
                        Finding(
                            rule_id=self.id,
                            position=Position(line=line_number + 1),
                            message="Admonition block should be preceded by a blank line",
                            severity=self.severity,
                            context=line_content,
                        )
                    )

        return findings
