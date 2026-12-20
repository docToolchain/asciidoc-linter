# inline.py - Shared helpers for inline AsciiDoc context
"""
Shared helpers that locate inline text Asciidoctor does not read as markup.

A rule that matches a macro anywhere in a raw line also matches it where the
author only quotes it. Inside an inline passthrough Asciidoctor renders the
text as typed, so a macro there is not a macro (issue #79). Monospace text
(`text`) is different: Asciidoctor still substitutes macros inside it. But it
marks text as code, so Markdown there is quoted, not a mistake (issue #82).
The helpers return spans instead of a changed line, so a rule keeps the true
text and columns.
"""

import re
from typing import List, Tuple

# (start, end) offsets in a line; end is exclusive, as in re.Match.span()
Span = Tuple[int, int]

# Inline passthroughs, in the order Asciidoctor resolves them:
# - pass:[text] and pass:q[text], up to the first unescaped closing bracket
# - +++text+++, ++text++ and $$text$$
# - +text+, which is also the inner part of literal monospace (`+text+`)
INLINE_PASSTHROUGH_PATTERN = re.compile(
    r"pass:[a-z,-]*\[.*?(?<!\\)\]"
    r"|(\+\+\+?|\$\$).*?\1"
    r"|(?<![\w;:\\])\+(?:\S|\S.*?\S)\+(?!\w)"
)

# Monospace text: `text` or ``text``. The text starts and ends with a character
# other than a space, so a lone backtick in prose does not open a span.
INLINE_MONOSPACE_PATTERN = re.compile(r"(`{1,2})(?!`)(?:\S|\S.*?\S)\1")


def find_passthrough_spans(line: str) -> List[Span]:
    """Return the span of every inline passthrough in ``line``."""
    return [match.span() for match in INLINE_PASSTHROUGH_PATTERN.finditer(line)]


def find_monospace_spans(line: str) -> List[Span]:
    """Return the span of every monospace text (`text`) in ``line``."""
    return [match.span() for match in INLINE_MONOSPACE_PATTERN.finditer(line)]


def is_inside(index: int, spans: List[Span]) -> bool:
    """True if the offset ``index`` lies inside one of ``spans``."""
    return any(start <= index < end for start, end in spans)
