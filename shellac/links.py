"""Which text in terminal output is a clickable link, and which links may be opened (FR-6).

GTK-free so the pattern and the safety rule are unit tested.
"""

from __future__ import annotations

from urllib.parse import urlparse

# What Ctrl+click may open. OSC 8 hyperlinks can name any scheme, so the allowed ones are
# listed: a program must not be able to launch an arbitrary protocol handler this way.
OPENABLE_SCHEMES = frozenset({"http", "https", "ftp", "ftps", "file", "mailto"})

# Ends on a character that is not sentence punctuation, so "see https://x.org/a." and
# "(https://x.org)" do not swallow the final "." or ")".
URL_PATTERN = (
    r"(?:https?|ftps?|file)://[^\s<>\"'`]*[^\s<>\"'`.,;:!?)\]}]"
    r"|mailto:[^\s<>\"'`]*[^\s<>\"'`.,;:!?)\]}]"
)


# An OSC 8 hyperlink hides its target behind any text ("https://docs…" can point at a script
# or a .desktop file in the repository), so a hidden link may not open local files. A file://
# URL written out in the output is visible and stays openable.
HIDDEN_LINK_SCHEMES = OPENABLE_SCHEMES - {"file"}


def is_openable(uri: str, *, hidden: bool = False) -> bool:
    """Whether ``uri`` may be opened; ``hidden``: an OSC 8 link, whose target is not shown."""
    allowed = HIDDEN_LINK_SCHEMES if hidden else OPENABLE_SCHEMES
    return urlparse(uri).scheme.lower() in allowed
