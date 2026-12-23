"""Patterns over a sequence of edges: ``(next p1 p2 ...)`` and
``(near p1 p2 ...)``.

A sequence pattern holds two patterns or more. Each matches one edge of a
sequence (the sentences of a text, in reading order), every one a later edge
than the one before it:

- ``next``: each pattern matches the edge right after the one before it.
- ``near``: every pattern after the first matches within its reach of the
  first pattern's edge, 3 edges unless the connector names another
  (``near5``).

A match is one per edge the first pattern matches, on the earliest later
edges that fit.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from itertools import product

import hyperbase.constants as const
from hyperbase.hyperedge import Hyperedge
from hyperbase.patterns.checks import near_reach, pattern_function
from hyperbase.patterns.matcher import ClassTest, Matcher, normalise_pattern


@dataclass(frozen=True, slots=True)
class SequencePattern:
    """A ``next`` or ``near`` pattern, read."""

    # "next" or "near".
    kind: str
    # How many edges after the first pattern's a ``near`` reaches.
    reach: int
    # Its patterns, in order: each matches one edge.
    members: tuple[Hyperedge, ...]

    @property
    def span(self) -> int:
        """The most edges after the first pattern's a match can reach."""
        return len(self.members) - 1 if self.kind == "next" else self.reach


@dataclass(frozen=True, slots=True)
class SequenceMatch:
    """One match of a pattern over a sequence of edges."""

    # The index of the edge each of the pattern's patterns matched, in order.
    at: tuple[int, ...]
    variables: dict[str, Hyperedge]
    # The index of the edge each variable was bound on.
    where: dict[str, int]


def sequence_pattern(pattern: Hyperedge) -> SequencePattern | None:
    """``pattern`` as a sequence pattern, None when it is not one (its
    connector is no ``next`` or ``near``). Raises ``ValueError`` for one
    with fewer than two patterns."""
    if pattern.atom:
        return None
    kind = pattern_function(pattern[0])
    if kind not in const.SEQUENCE_FUNCTIONS:
        return None
    members = tuple(pattern[1:])
    if len(members) < 2:
        raise ValueError(f"{kind} pattern function needs at least two arguments")
    return SequencePattern(kind, near_reach(pattern[0]), members)


def place(
    sequence: SequencePattern,
    start: int,
    end: int,
    matches: Callable[[int, int], bool],
) -> tuple[int, ...] | None:
    """Where each pattern of ``sequence`` matches, for a match whose first
    pattern is on the edge at ``start`` of a sequence ending before ``end``:
    the index of each pattern's edge, None when there is no such match.
    ``matches(k, i)`` says whether pattern ``k`` matches the edge at ``i``.
    """
    if not start < end or not matches(0, start):
        return None
    at = [start]
    if sequence.kind == "next":
        for k in range(1, len(sequence.members)):
            i = start + k
            if i >= end or not matches(k, i):
                return None
            at.append(i)
        return tuple(at)
    # The earliest edge that fits each pattern in turn: a later one leaves
    # the patterns after it no more room.
    last = min(end - 1, start + sequence.reach)
    i = start + 1
    for k in range(1, len(sequence.members)):
        while i <= last and not matches(k, i):
            i += 1
        if i > last:
            return None
        at.append(i)
        i += 1
    return tuple(at)


def match_sequence(
    edges: Sequence[Hyperedge],
    pattern: Hyperedge | str | list[object] | tuple[object, ...],
    classes: ClassTest | None = None,
) -> list[SequenceMatch]:
    """Matches a pattern over a sequence of edges, in the order of the edges
    its first pattern matches. A ``next`` or ``near`` pattern matches each of
    its patterns on one edge (see the module); any other pattern is matched
    on each edge by itself.

    A match gives the edges it is on, its variables, and the edge each was
    bound on. A variable two of the patterns name keeps the value of the
    first that binds it. An edge a pattern matches in more than one way
    gives a match per way.
    """
    normalised = normalise_pattern(pattern)
    if normalised is None:
        return []
    sequence = sequence_pattern(normalised)
    members = sequence.members if sequence is not None else (normalised,)
    found: dict[tuple[int, int], list[dict[str, Hyperedge]]] = {}

    def results(k: int, i: int) -> list[dict[str, Hyperedge]]:
        if (k, i) not in found:
            found[(k, i)] = Matcher(
                edge=edges[i], pattern=members[k], classes=classes
            ).results
        return found[(k, i)]

    out: list[SequenceMatch] = []
    for start in range(len(edges)):
        at: tuple[int, ...] | None
        if sequence is None:
            at = (start,) if results(0, start) else None
        else:
            at = place(sequence, start, len(edges), lambda k, i: bool(results(k, i)))
        if at is None:
            continue
        seen: list[dict[str, Hyperedge]] = []
        for ways in product(*(results(k, i) for k, i in enumerate(at))):
            variables: dict[str, Hyperedge] = {}
            where: dict[str, int] = {}
            for i, bound in zip(at, ways, strict=True):
                for name, value in bound.items():
                    if name not in variables:
                        variables[name] = value
                        where[name] = i
            if variables in seen:
                continue
            seen.append(variables)
            out.append(SequenceMatch(at, variables, where))
    return out
