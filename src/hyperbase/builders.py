from __future__ import annotations

import itertools
from collections.abc import Iterable, Iterator
from typing import Any, cast

from hyperbase.constants import ATOM_ENCODE_TABLE
from hyperbase.edge_record import EdgeRecord
from hyperbase.hyperedge import Atom, Hyperedge, UniqueAtom


def str_to_atom(s: str) -> str:
    """Converts a string into a valid atom."""
    return s.lower().translate(ATOM_ENCODE_TABLE)


def _edge_str_has_outer_parens(edge_str: str) -> bool:
    """Check if string representation of edge is delimited by outer
    parenthesis.
    """
    if len(edge_str) < 2:
        return False
    return edge_str[0] == "("


def split_edge_str(edge_str: str) -> tuple[str, ...]:
    """Shallow split into tokens of a string representation of an edge,
    without outer parenthesis.
    """
    start = 0
    depth = 0
    str_length = len(edge_str)
    active = 0
    tokens: list[str] = []
    for i in range(str_length):
        c = edge_str[i]
        if c == " ":
            if active and depth == 0:
                tokens.append(edge_str[start:i])
                active = 0
        elif c == "(":
            if depth == 0:
                active = 1
                start = i
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                tokens.append(edge_str[start : i + 1])
                active = 0
            elif depth < 0:
                raise ValueError(f"Unbalanced parenthesis in edge string: '{edge_str}'")
        else:
            if not active:
                active = 1
                start = i

    if active:
        if depth > 0:
            raise ValueError(f"Unbalanced parenthesis in edge string: '{edge_str}'")
        else:
            tokens.append(edge_str[start:])

    return tuple(tokens)


def _hedge_from_str(source: str) -> Hyperedge:
    """Iteratively parse an edge string into a Hyperedge.

    Uses an explicit stack rather than recursion so that pathologically
    nested edge strings cannot exhaust Python's call stack. Each frame in
    the stack represents one open ``(...)`` group being assembled and
    holds: ``[parens_flag, tokens, next_token_index, children_built]``.
    """
    edge_str = source.strip().replace("\n", " ")
    parens = _edge_str_has_outer_parens(edge_str)
    inner = edge_str[1:-1] if parens else edge_str

    tokens = split_edge_str(inner)
    if not tokens:
        raise ValueError(f"Edge string is empty: '{source}'")

    stack: list[list[Any]] = [[parens, tokens, 0, []]]
    final: Hyperedge | None = None

    while stack:
        frame = stack[-1]
        if frame[2] >= len(frame[1]):
            # All tokens for this frame consumed; build the edge.
            children: list[Hyperedge] = frame[3]
            frame_parens: bool = frame[0]
            if len(children) == 1 and isinstance(children[0], Atom):
                child_atom: Atom = children[0]
                built: Hyperedge = Atom(
                    child_atom.atom_str,
                    frame_parens or child_atom.parens,
                    text=child_atom._text,
                    tok_pos=child_atom.tok_pos,
                    text_span=child_atom.text_span,
                    extra_tok_pos=child_atom.extra_tok_pos,
                )
            elif children:
                built = Hyperedge(tuple(children))
            else:
                # Unreachable: empty token lists are rejected before push,
                # but keep the guard for defensiveness.
                raise ValueError(f"Edge string is empty: '{source}'")
            stack.pop()
            if stack:
                stack[-1][3].append(built)
            else:
                final = built
            continue

        token = frame[1][frame[2]]
        frame[2] += 1
        if _edge_str_has_outer_parens(token):
            inner_tok = token[1:-1]
            sub_tokens = split_edge_str(inner_tok)
            if not sub_tokens:
                raise ValueError(f"Edge string is empty: '{token}'")
            stack.append([True, sub_tokens, 0, []])
        else:
            frame[3].append(Atom(token))

    assert final is not None  # loop guarantees this
    return final


def tok_pos_index(atom: Hyperedge) -> int:
    """The token position a ``tok_pos`` atom holds.

    Read from the atom string, so a position stored in parentheses (``(16)``,
    which ``hedge`` keeps as a parenthesized atom) reads as 16. A multi-token
    atom's leaf ``(p0 p1 ...)`` reads as its first token (see
    :func:`tok_pos_extra`).
    """
    if _is_multi_leaf(atom):
        return tok_pos_index(atom[0])
    return int(getattr(atom, "atom_str", str(atom)))


def _is_multi_leaf(leaf: Hyperedge) -> bool:
    return not leaf.atom and len(leaf) >= 2 and all(c.atom for c in leaf)


def tok_pos_extra(leaf: Hyperedge) -> tuple[int, ...]:
    """The tokens after the first in a multi-token atom's leaf, else ``()``.

    A multi-token atom spells several tokens: a pair atom its opener and closer
    (``(5 7)``), a number written across tokens all of them (``(3 4 5 6)``).
    """
    if not _is_multi_leaf(leaf):
        return ()
    extra = tuple(tok_pos_index(c) for c in leaf[1:])
    return extra if all(p >= 0 for p in extra) else ()


def tok_pos_leaf(atom: Atom) -> Hyperedge:
    """The ``tok_pos`` leaf for *atom*: its index, ``-1`` for none, or
    ``(p0 p1 ...)`` for a multi-token atom."""
    pos = atom.tok_pos if atom.tok_pos is not None else -1
    if atom.extra_tok_pos and pos >= 0:
        return Hyperedge(tuple(Atom(str(p)) for p in (pos, *atom.extra_tok_pos)))
    return Atom(str(pos))


def _collect_positions(tok_pos: Hyperedge) -> list[int]:
    """Collect all valid (>= 0) token positions from a tok_pos tree."""
    if tok_pos.atom:
        pos = tok_pos_index(tok_pos)
        return [pos] if pos >= 0 else []
    else:
        positions: list[int] = []
        for sub in tok_pos:
            positions.extend(_collect_positions(sub))
        return positions


def _compute_token_offsets(
    tokens: list[str], text: str
) -> list[tuple[int, int] | None]:
    """Cursor-scan ``text`` for each token in order, returning per-token
    (start, end) byte offsets. Tokens that can't be located after the running
    cursor get ``None`` and the cursor is left unchanged so a single failed
    token does not poison the rest of the sentence.
    """
    spans: list[tuple[int, int] | None] = []
    cursor = 0
    for tok in tokens:
        idx = text.find(tok, cursor)
        if idx < 0:
            spans.append(None)
        else:
            spans.append((idx, idx + len(tok)))
            cursor = idx + len(tok)
    return spans


def _rebuild_with_metadata(
    edge: Hyperedge,
    tok_pos: Hyperedge,
    tokens: list[str],
    text: str,
    offsets: list[tuple[int, int] | None],
    claimed: frozenset[int],
) -> Hyperedge:
    """Recursively rebuild an edge, populating per-atom tok_pos/text_span and
    per-non-atom continuity-aware ``text``. ``claimed`` is the global set of
    token positions actually mapped to atoms anywhere in the loaded root.
    """
    if edge.atom:
        atom = cast(Atom, edge)
        pos = tok_pos_index(tok_pos)
        if pos < 0:
            return Atom(atom.atom_str, atom.parens)
        span = offsets[pos] if 0 <= pos < len(offsets) else None
        atom_text = (
            text[span[0] : span[1]]
            if span is not None
            else (tokens[pos] if 0 <= pos < len(tokens) else None)
        )
        extra = tok_pos_extra(tok_pos)
        if extra:
            atom_text = _multi_token_text((pos, *extra), text, tokens, offsets)
        return Atom(
            atom.atom_str,
            atom.parens,
            text=atom_text,
            tok_pos=pos,
            text_span=span,
            extra_tok_pos=extra,
        )
    else:
        new_children = tuple(
            _rebuild_with_metadata(
                sub_edge, sub_tok_pos, tokens, text, offsets, claimed
            )
            for sub_edge, sub_tok_pos in zip(edge, tok_pos, strict=False)
        )
        sub_text = _derive_subedge_text(new_children, text, tokens, offsets, claimed)
        return Hyperedge(new_children, text=sub_text)


def _multi_token_text(
    positions: tuple[int, ...],
    text: str,
    tokens: list[str],
    offsets: list[tuple[int, int] | None],
) -> str | None:
    """Text of a multi-token atom: the source slice when its tokens are
    consecutive (``-100,000``), else the tokens joined (a pair's ``()``)."""
    if any(not 0 <= p < len(tokens) for p in positions):
        return None
    spans = [offsets[p] if p < len(offsets) else None for p in positions]
    consecutive = all(b == a + 1 for a, b in itertools.pairwise(positions))
    if consecutive and spans[0] is not None and spans[-1] is not None:
        return text[spans[0][0] : spans[-1][1]]
    return "".join(tokens[p] for p in positions)


def _derive_subedge_text(
    children: tuple[Hyperedge, ...],
    root_text: str,
    root_tokens: list[str],
    offsets: list[tuple[int, int] | None],
    claimed: frozenset[int],
) -> str | None:
    """Continuity-aware text derivation for a non-atomic edge.

    Walks the descendant atoms, uses their ``tok_pos`` to identify which
    source positions the sub-edge references (``used``), and slices the
    root's ``text`` per contiguous run. A run is broken only by a position
    in ``claimed`` (a real atom anywhere in the root) that is not in
    ``used`` -- synthetic atoms and unclaimed tokens (e.g. punctuation that
    no atom maps to) keep the run continuous.
    """
    used_positions: set[int] = set()
    span_by_pos: dict[int, tuple[int, int] | None] = {}
    for a in _walk_atoms(children):
        atom = cast(Atom, a)
        if atom.tok_pos is not None:
            used_positions.add(atom.tok_pos)
            span_by_pos.setdefault(atom.tok_pos, atom.text_span)
        # a multi-token atom's further tokens belong to whatever edge holds it
        for extra in atom.extra_tok_pos:
            used_positions.add(extra)
            span_by_pos.setdefault(
                extra, offsets[extra] if 0 <= extra < len(offsets) else None
            )
    used: list[int] = sorted(used_positions)
    if not used:
        return None

    # Group used positions into runs, splitting whenever a claimed-but-unused
    # position falls between two consecutive used positions.
    used_set = set(used)
    runs: list[list[int]] = [[used[0]]]
    for prev, curr in itertools.pairwise(used):
        broken = any(prev < p < curr and p not in used_set for p in claimed)
        if broken:
            runs.append([curr])
        else:
            runs[-1].append(curr)

    slices: list[str] = []
    for run in runs:
        first_span = span_by_pos.get(run[0])
        last_span = span_by_pos.get(run[-1])
        if first_span is not None and last_span is not None:
            slices.append(root_text[first_span[0] : last_span[1]])
        else:
            # Local fallback: token-join for this run.
            slices.append(
                " ".join(root_tokens[p] for p in run if 0 <= p < len(root_tokens))
            )
    return " ".join(slices)


def _walk_atoms(edges: tuple[Hyperedge, ...]) -> Iterator[Hyperedge]:
    for e in edges:
        if e.atom:
            yield e
        else:
            yield from _walk_atoms(tuple(e))


def hedge(
    source: str | Hyperedge | list | tuple | EdgeRecord,
) -> Hyperedge:
    """Create a hyperedge."""
    if isinstance(source, EdgeRecord):
        _source = source
        offsets = _compute_token_offsets(_source.tokens, _source.text)
        # Compute claimed = all token positions referenced by atoms in the
        # original edge tree. Used to detect real (non-synthetic, non-padding)
        # discontinuities in sub-edge text derivation.
        claimed = frozenset(_collect_positions(_source.tok_pos))
        edge = _rebuild_with_metadata(
            _source.edge,
            _source.tok_pos,
            _source.tokens,
            _source.text,
            offsets,
            claimed,
        )
        # Keep the atom-span text that _rebuild_with_metadata already derived
        # for the root (first atom -> last atom, excluding any prefix/suffix
        # tokens that no atom maps to, e.g. a trailing "-" or "."). Store the
        # full-sentence tokens and the untrimmed source text on the root so
        # later span-based derivation (transforms) can slice against the
        # original coordinate space that the atoms' text_span offsets index.
        object.__setattr__(edge, "tokens", tuple(_source.tokens))
        object.__setattr__(edge, "_source_text", _source.text)
        return edge
    if type(source) in {tuple, list}:
        _source = cast(Iterable, source)
        return Hyperedge(tuple(hedge(item) for item in _source))
    elif type(source) is str:
        return _hedge_from_str(source)
    elif type(source) in {Hyperedge, Atom, UniqueAtom}:
        return source  # type: ignore
    else:
        raise TypeError(
            f"Cannot create hyperedge from {type(source).__name__}: {source!r}"
        )


def build_atom(text: str, *parts: str) -> Atom:
    """Build an atom from text and other parts."""
    atom = str_to_atom(text)
    parts_str = "/".join([part for part in parts if part])
    if len(parts_str) > 0:
        atom_str = "".join((atom, "/", parts_str))
    return Atom(atom_str)
