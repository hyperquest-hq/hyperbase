import re
from enum import Enum


class EdgeType(str, Enum):
    """SH edge types."""

    CONCEPT = "C"
    PREDICATE = "P"
    MODIFIER = "M"
    BUILDER = "B"
    TRIGGER = "T"
    CONJUNCTION = "J"
    RELATION = "R"
    SPECIFIER = "S"


class ArgRole(str, Enum):
    """Argument roles for predicates and builders.

    Every role letter that can occur in a *pattern* or in legacy data, which is
    why the ordering table below covers all of them. What a well-formed edge may
    carry is the much narrower set in :data:`ARGROLE_LETTERS`.
    """

    MAIN = "m"
    SUBJECT = "s"
    PASSIVE = "p"
    AGENT = "a"
    COMPLEMENT = "c"
    OBJECT = "o"
    INDIRECT = "i"
    PARATAXIS = "t"
    INTERJECTION = "j"
    SPECIFICATION = "x"
    RELATIVE = "r"
    UNDETERMINED = "?"


# Pre-defined system atoms. These belong to the pattern machinery, not to
# parser output.
compound_noun_builder = "+/B/."
possessive_builder = "poss/Bp.am/."
list_of_matches_builder = "list/J/."

# Pattern functions
PATTERN_FUNCTIONS: set[str] = {
    "var",
    "atoms",
    "lemma",
    "any",
    "deep",
    "class",
    "and",
    "or",
    "not",
    "next",
    "near",
}

# The pattern functions whose patterns match one edge each, one after the
# other along a sequence of edges (see ``hyperbase.patterns.sequence``).
SEQUENCE_FUNCTIONS: set[str] = {"next", "near"}

# How many edges after its first pattern's a ``near`` reaches when its
# connector names no number (``near5`` reaches 5).
NEAR_REACH = 3

# Every argrole letter a well-formed edge may carry, on any connector. Parsers
# use this order as the label order of their arc-role head: keep it stable.
ARGROLE_LETTERS: tuple[str, ...] = ("s", "o", "x", "m", "a")
# Valid argrole letters by connector main type.
VALID_P_ARGROLES: frozenset[str] = frozenset("sox")
VALID_B_ARGROLES: frozenset[str] = frozenset("ma")
# Roles that may appear at most once on a single connector.
SINGLETON_ARGROLES: tuple[str, ...] = ("s", "o", "a", "m")

# Bracket and quote pairs, opener -> closer. Text enclosed in a pair is wrapped
# in a one-argument *pair conjunction* whose root spells both symbols:
# ``(%28%29/Jx portugal/Cp)``, ``(""/Jx (red/Ma mary/Cp))``. The atom is aligned
# to the opener and claims the closer too. Curly single quotes are absent
# because tokenizers fold them onto ``'``; ``<>`` is absent because it is
# far more often a comparison than a bracket.
SYMBOL_PAIRS: dict[str, str] = {
    "(": ")",
    "[": "]",
    "{": "}",
    "\uff08": "\uff09",  # fullwidth parentheses
    "\uff3b": "\uff3d",  # fullwidth square brackets
    '"': '"',
    "'": "'",
    "''": "''",  # double apostrophe as a quote; the tokenizer may split it
    "\u201c": "\u201d",  # English double quotes
    "\u201e": "\u201c",  # German double quotes
    "\u00ab": "\u00bb",  # guillemets
    "\u2039": "\u203a",  # single guillemets
    "\u300c": "\u300d",  # CJK corner brackets
    "\u300e": "\u300f",  # CJK white corner brackets
    "\u300a": "\u300b",  # CJK double angle brackets
    "\u3008": "\u3009",  # CJK angle brackets
    "\u3010": "\u3011",  # CJK black lenticular brackets
}
_PAIR_ROOTS: dict[str, tuple[str, str]] = {
    opener + closer: (opener, closer) for opener, closer in SYMBOL_PAIRS.items()
}


def pair_symbols(decoded_root: str) -> tuple[str, str] | None:
    """``(opener, closer)`` if *decoded_root* spells a pair of :data:`SYMBOL_PAIRS`.

    Expects a percent-decoded root (``'()'``, not ``'%28%29'``).
    """
    return _PAIR_ROOTS.get(decoded_root)


# Argument role ordering for normalisation
argrole_order: dict[str, int] = {
    ArgRole.MAIN: -1,
    ArgRole.SUBJECT: 0,
    ArgRole.PASSIVE: 1,
    ArgRole.AGENT: 2,
    ArgRole.COMPLEMENT: 3,
    ArgRole.OBJECT: 4,
    ArgRole.INDIRECT: 5,
    ArgRole.PARATAXIS: 6,
    ArgRole.INTERJECTION: 7,
    ArgRole.SPECIFICATION: 8,
    ArgRole.RELATIVE: 9,
    ArgRole.UNDETERMINED: 10,
}

# Atom URL-encoding table: char -> percent-encoded form
# Order matters for sequential replace, but with translate/re.sub it doesn't.
_ATOM_ENCODE_CHARS: dict[str, str] = {
    "%": "%25",
    "/": "%2f",
    " ": "%20",
    "(": "%28",
    ")": "%29",
    ".": "%2e",
    "*": "%2a",
    "&": "%26",
    "@": "%40",
    "\n": "%0a",
    "\r": "%0d",
}

# str.translate table for encoding (single char -> multi-char string)
ATOM_ENCODE_TABLE: dict[int, str] = {ord(k): v for k, v in _ATOM_ENCODE_CHARS.items()}

# Decode map: percent-encoded form -> char
_ATOM_DECODE_MAP: dict[str, str] = {v: k for k, v in _ATOM_ENCODE_CHARS.items()}

# Compiled pattern matching any percent-encoded token
_ATOM_DECODE_RE: re.Pattern[str] = re.compile(
    "|".join(re.escape(code) for code in _ATOM_DECODE_MAP)
)


def atom_decode(s: str) -> str:
    """Decode all percent-encoded sequences in a single pass."""
    return _ATOM_DECODE_RE.sub(lambda m: _ATOM_DECODE_MAP[m.group()], s)
