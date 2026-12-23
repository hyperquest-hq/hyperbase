from __future__ import annotations

import re
from typing import TYPE_CHECKING

import hyperbase.constants as const

if TYPE_CHECKING:
    from hyperbase.hyperedge import Hyperedge


def is_wildcard(edge: Hyperedge) -> bool:
    """Check if edge is a wildcard pattern matcher."""
    if edge.atom:
        root = edge.root()  # type: ignore[union-attr]
        return root[0] in {"*", "."} or root[0].isupper()
    return False


def is_pattern(edge: Hyperedge) -> bool:
    """Check if edge defines a pattern (contains at least one matcher)."""
    if edge.atom:
        return is_wildcard(edge) or "{" in edge.argroles() or "[" in edge.argroles()
    if is_fun_pattern(edge):
        return True
    return any(is_pattern(item) for item in edge)


# A ``near`` naming its reach: ``near5``.
_NEAR = re.compile(r"near([1-9][0-9]*)")


def pattern_function(connector: Hyperedge) -> str | None:
    """The pattern function a connector names, None when it names none: one
    of ``PATTERN_FUNCTIONS`` (var, atoms, any, and, or, not, ...), untyped. A
    ``near`` followed by its reach (``near5``) is ``near``."""
    name = str(connector)
    if name in const.PATTERN_FUNCTIONS:
        return name
    if _NEAR.fullmatch(name):
        return "near"
    return None


def near_reach(connector: Hyperedge) -> int:
    """How many edges after its first pattern's the ``near`` with this
    connector reaches: the number it names, ``NEAR_REACH`` when it names
    none."""
    numbered = _NEAR.fullmatch(str(connector))
    return int(numbered.group(1)) if numbered else const.NEAR_REACH


def is_fun_pattern(edge: Hyperedge) -> bool:
    """Check if edge is a functional pattern: its connector names a pattern
    function (see :func:`pattern_function`)."""
    if edge.atom:
        return False
    return pattern_function(edge[0]) is not None


def is_variable(edge: Hyperedge) -> bool:
    """Check if edge is a pattern variable."""
    if edge.atom:
        root = edge.root()  # type: ignore[union-attr]
        return root[0].isupper() or (
            root[0] in {"*", "."} and len(root) > 1 and root[1].isupper()
        )
    return (
        str(edge[0]) == "var"
        and len(edge) == 3
        and edge[2].atom
        and "/" not in str(edge[2])
    )


def contains_variable(edge: Hyperedge) -> bool:
    """Check if edge contains any pattern variable."""
    if edge.atom:
        return is_variable(edge)
    if is_variable(edge):
        return True
    return any(contains_variable(sub) for sub in edge)


def variable_name(edge: Hyperedge) -> str:
    """Return the variable name of a pattern variable edge."""
    if edge.atom:
        root = edge.root()  # type: ignore[union-attr]
        if root[0].isupper():
            return root
        elif root[0] in {"*", "."} and len(root) > 1 and root[1].isupper():
            return root[1:]
        else:
            raise ValueError(f"'{root}' is not a variable")
    if is_variable(edge):
        return str(edge[2])
    raise ValueError(f"'{edge!s}' is not a variable")
