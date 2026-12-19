# lists.py - Shared helpers for recognising AsciiDoc list lines
"""
Shared helpers that tell which kind of list line a raw line is.

A rule that reads only the first characters of a line takes ``*a. Term:::``
or ``-v:: Verbose`` for a list item with a missing space. Asciidoctor reads
both as description-list terms. The patterns here mirror Asciidoctor's own,
so every rule draws the same line (issue #80).
"""

import re

# Description-list term: "Term::", "Term:::", "Term::::" or "Term;;", followed
# by the end of the line or by a space and the description. A line comment is
# never a term. Mirrors Asciidoctor's DescriptionListRx.
DESCRIPTION_LIST_TERM_PATTERN = re.compile(
    r"^(?!//[^/])[ \t]*[^ \t].*?(?::{2,4}|;;)(?:$|[ \t]+.*$)"
)


def is_description_list_term(line: str) -> bool:
    """True if ``line`` opens a description-list entry (``Term:: text``)."""
    return DESCRIPTION_LIST_TERM_PATTERN.match(line.rstrip()) is not None
