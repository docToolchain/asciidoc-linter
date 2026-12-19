# block_rules.py - Rules for checking AsciiDoc blocks

from typing import List, Dict, Any, Union
from .base import Rule, Finding, Severity, Position, mask_verbatim_blocks


class UnterminatedBlockRule(Rule):
    """Rule to check for unterminated blocks in AsciiDoc files."""

    def __init__(self):
        super().__init__()
        self.id = "BLOCK001"
        self.block_markers = {
            "----": "listing block",
            "====": "example block",
            "****": "sidebar block",
            "....": "literal block",
            "____": "quote block",
            "|===": "table block",
            "////": "comment block",
            "++++": "passthrough block",
        }
        self.open_blocks = {}

    @property
    def description(self) -> str:
        return "Checks for blocks that are not properly terminated"

    def check_line(
        self, line: str, line_num: int, document: List[str]
    ) -> List[Finding]:
        findings = []
        stripped_line = line.strip()

        if stripped_line in self.block_markers:
            if stripped_line in self.open_blocks:
                # This is a closing delimiter
                del self.open_blocks[stripped_line]
            else:
                # This is an opening delimiter
                self.open_blocks[stripped_line] = line_num

                # Look ahead for matching end delimiter
                is_terminated = False
                for i, next_line in enumerate(
                    document[line_num + 1 :], start=line_num + 1
                ):
                    if next_line.strip() == stripped_line:
                        is_terminated = True
                        break

                if not is_terminated:
                    findings.append(
                        Finding(
                            rule_id=self.id,
                            position=Position(line=line_num + 1),
                            message=f"Unterminated {self.block_markers[stripped_line]} starting",
                            severity=Severity.ERROR,
                            context=line,
                        )
                    )

        return findings

    def check(self, document: Union[Dict[str, Any], List[Any]]) -> List[Finding]:
        findings = []
        self.open_blocks = {}  # Reset open blocks

        # Convert document to lines if it's not already
        if isinstance(document, dict):
            lines = document.get("content", "").splitlines()
        elif isinstance(document, str):
            lines = document.splitlines()
        else:
            lines = document
        lines = mask_verbatim_blocks(lines)

        for line_num, line in enumerate(lines):
            if isinstance(line, str):
                findings.extend(self.check_line(line, line_num, lines))

        return findings


class BlockSpacingRule(Rule):
    """Rule to check for proper spacing around blocks."""

    def __init__(self):
        super().__init__()
        self.id = "BLOCK002"
        self.block_markers = {
            "----",
            "====",
            "****",
            "....",
            "____",
            "|===",
            "////",
            "++++",
        }
        self.open_blocks = {}

    @property
    def description(self) -> str:
        return "Checks for proper blank lines around blocks"

    def check_line(
        self, line: str, line_num: int, document: List[str]
    ) -> List[Finding]:
        stripped_line = line.strip()
        if stripped_line not in self.block_markers:
            return []
        if stripped_line in self.open_blocks:
            # This is a closing delimiter
            del self.open_blocks[stripped_line]
            return self._check_after_block(line_num, document)
        # This is an opening delimiter
        findings = self._check_before_block(line_num, document)
        self.open_blocks[stripped_line] = line_num
        return findings

    def _check_before_block(self, line_num: int, document: List[str]) -> List[Finding]:
        """Report an opening delimiter that directly follows other content."""
        prev_index = self._previous_content_index(line_num, document)
        if prev_index < 0:
            return []  # The start of the file is a valid boundary
        if self._is_boundary(document[prev_index].strip()):
            return []
        return [
            Finding(
                rule_id=self.id,
                position=Position(line=line_num + 1),
                message="Block should be preceded by a blank line",
                severity=Severity.WARNING,
                context=document[line_num],
            )
        ]

    def _check_after_block(self, line_num: int, document: List[str]) -> List[Finding]:
        """Report content that directly follows a closing delimiter."""
        next_index = line_num + 1
        if next_index >= len(document):
            return []  # The end of the file is a valid boundary
        if self._is_boundary(document[next_index].strip()):
            return []
        return [
            Finding(
                rule_id=self.id,
                position=Position(line=next_index + 1),
                message="Block should be followed by a blank line",
                severity=Severity.WARNING,
                context=document[next_index],
            )
        ]

    def _previous_content_index(self, line_num: int, document: List[str]) -> int:
        """Index of the nearest line above that is not a block prefix, or -1."""
        index = line_num - 1
        while index >= 0 and self._is_block_prefix(document[index].strip()):
            index -= 1
        return index

    @staticmethod
    def _is_boundary(line: str) -> bool:
        """True for a line a block may touch: a blank line or one starting
        with = (a section title or an example block delimiter)"""
        return not line or line.startswith("=")

    @staticmethod
    def _is_block_prefix(line: str) -> bool:
        """True for block attribute lines ([source]), block titles (.Title)
        and line comments (// ...), but not comment block delimiters (////)"""
        is_attribute = line.startswith("[") and line.endswith("]")
        is_title = len(line) > 1 and line[0] == "." and line[1] not in ". "
        is_comment = line.startswith("//") and not line.startswith("///")
        return is_attribute or is_title or is_comment

    def check(self, document: Union[Dict[str, Any], List[Any]]) -> List[Finding]:
        findings = []
        self.open_blocks = {}  # Reset open blocks

        # Convert document to lines if it's not already
        if isinstance(document, dict):
            lines = document.get("content", "").splitlines()
        elif isinstance(document, str):
            lines = document.splitlines()
        else:
            lines = document
        lines = mask_verbatim_blocks(lines)

        for line_num, line in enumerate(lines):
            if isinstance(line, str):
                findings.extend(self.check_line(line, line_num, lines))

        return findings
