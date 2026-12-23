from __future__ import annotations

from hyperbase.patterns.combine import common_pattern, merge_patterns
from hyperbase.patterns.matcher import Matcher, match_pattern, normalise_pattern
from hyperbase.patterns.sequence import (
    SequenceMatch,
    SequencePattern,
    match_sequence,
    sequence_pattern,
)

__all__ = [
    "Matcher",
    "SequenceMatch",
    "SequencePattern",
    "common_pattern",
    "match_pattern",
    "match_sequence",
    "merge_patterns",
    "normalise_pattern",
    "sequence_pattern",
]
