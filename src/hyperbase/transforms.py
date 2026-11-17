from __future__ import annotations

from collections.abc import Iterator
from typing import cast

import hyperbase.constants as const
from hyperbase.builders import hedge, tok_pos_leaf
from hyperbase.constants import EdgeType
from hyperbase.hyperedge import Atom, Hyperedge, UniqueAtom


def normalise(edge: Hyperedge) -> Hyperedge:
    """Return a normalised copy of the edge (argument roles sorted)."""
    if edge.atom:
        atom = cast(Atom, edge)
        if atom.mtype() in {EdgeType.BUILDER, EdgeType.PREDICATE}:
            ar = atom.argroles()
            if len(ar) > 0:
                if ar[0] == "{":
                    ar = ar[1:-1]
                    unordered = True
                else:
                    unordered = False
                if "[" not in ar:
                    ar = "".join(
                        sorted(ar, key=lambda argrole: const.argrole_order[argrole])
                    )
                if unordered:
                    ar = f"{{{ar}}}"
                return replace_argroles(atom, ar)  # type: ignore[return-value]
        return atom
    else:
        conn = edge[0]
        ar = conn.argroles()
        if ar != "":
            if ar[0] == "{":
                ar = ar[1:-1]
            roles_edges_sorted = sorted(
                zip(ar, edge[1:], strict=False),
                key=lambda role_edge: const.argrole_order[role_edge[0]],
            )
            edge = hedge([conn, *[role_edge[1] for role_edge in roles_edges_sorted]])
        return hedge([normalise(subedge) for subedge in edge])


def simplify(
    edge: Hyperedge, subtypes: bool = False, namespaces: bool = False
) -> Hyperedge:
    """Return a simplified copy of the edge."""
    if edge.atom:
        atom = cast(Atom, edge)
        parts = atom.parts()
        if len(parts) < 2:
            return atom
        role = atom.type() if subtypes else atom.mtype()
        ar = atom.argroles()
        if len(ar) > 0:
            role = f"{role}.{ar}"
        parts[1] = role
        if len(parts) > 2 and not namespaces:
            parts = parts[:2]
        atom_str = "/".join(parts)
        return Atom(
            atom_str,
            tok_pos=atom.tok_pos,
            text_span=atom.text_span,
            extra_tok_pos=atom.extra_tok_pos,
        )
    else:
        return hedge(
            [
                simplify(subedge, subtypes=subtypes, namespaces=namespaces)
                for subedge in edge
            ]
        )


def replace_atom(
    edge: Hyperedge, old: Atom, new: Hyperedge, unique: bool = False
) -> Hyperedge:
    """Return a copy with every instance of *old* replaced by *new*."""
    if edge.atom:
        edge_atom = cast(Atom, edge)
        if unique:
            matched = UniqueAtom(edge_atom) == UniqueAtom(old)  # type: ignore[arg-type]
        else:
            matched = edge_atom == old
        if matched:
            return _maybe_inherit_atom_metadata(new, edge_atom)
        return edge
    else:
        return Hyperedge(
            tuple(replace_atom(item, old, new, unique=unique) for item in edge)
        )


def _maybe_inherit_atom_metadata(new: Hyperedge, source: Atom) -> Hyperedge:
    """If *new* is an atom with the same root as *source* and carries no
    source-position metadata of its own, return a copy that inherits
    ``tok_pos``/``text_span``/``text`` from *source*. Otherwise *new* is
    returned unchanged.
    """
    if not new.atom:
        return new
    new_atom = cast(Atom, new)
    if new_atom.tok_pos is not None or new_atom.text_span is not None:
        return new
    if new_atom.root() != source.root():
        return new
    if source.tok_pos is None and source.text_span is None and source._text is None:
        return new
    return Atom(
        new_atom.atom_str,
        new_atom.parens,
        text=source._text,
        tok_pos=source.tok_pos,
        text_span=source.text_span,
        extra_tok_pos=source.extra_tok_pos,
    )


def _is_conjunction(edge: Hyperedge) -> bool:
    """True if *edge* is a conjunction construction, ``(and/J a b)``.

    Its ``mtype`` is that of its first member, so a conjunction of predicates
    reports ``P`` and reaches the predicate/builder branches below -- where
    "the connector's roles" means every member's, not the first one's.
    """
    if edge.atom or len(edge) < 2:
        return False
    connector = edge[0]
    if connector.atom:
        atom: Hyperedge | None = connector
    elif len(connector) == 2 and connector[1].atom:
        atom = connector[1]  # a modifier-wrapped connector
    else:
        atom = None
    return atom is not None and atom.mtype() == EdgeType.CONJUNCTION


def _carries_argroles(edge: Hyperedge) -> bool:
    """True if *edge* is the kind of thing an argrole signature belongs on.

    A conjunction may mix a relation with a concept -- ``(and/J runs/P.s
    dog/C)`` -- and ``dog/C.s`` is not an atom, so a member that is neither a
    predicate nor a builder is left alone when the roles are distributed.
    """
    return edge.mtype() in {EdgeType.PREDICATE, EdgeType.BUILDER}


def replace_argroles(edge: Hyperedge, argroles: str | None) -> Hyperedge:
    """Return a copy with the connector's argument roles replaced."""
    if edge.atom:
        atom = cast(Atom, edge)
        if argroles is None or argroles == "":
            return _remove_argroles(atom)
        parts = atom.atom_str.split("/")
        if len(parts) < 2:
            return atom
        role = parts[1].split(".")
        if len(role) < 2:
            role.append(argroles)
        else:
            role[1] = argroles
        parts = [parts[0], ".".join(role), *parts[2:]]
        return Atom(
            "/".join(parts),
            tok_pos=atom.tok_pos,
            text_span=atom.text_span,
            extra_tok_pos=atom.extra_tok_pos,
        )
    else:
        st = edge.mtype()
        if st in {EdgeType.CONCEPT, EdgeType.RELATION}:
            new_edge = [replace_argroles(edge[0], argroles)]
            new_edge += edge[1:]
            return Hyperedge(new_edge)
        elif st in {EdgeType.PREDICATE, EdgeType.BUILDER}:
            if _is_conjunction(edge):
                # The relation's arguments belong to every conjoined member, so
                # the signature goes on all of them; rewriting only the first
                # leaves the members disagreeing.
                return Hyperedge(
                    [
                        edge[0],
                        *[
                            replace_argroles(member, argroles)
                            if _carries_argroles(member)
                            else member
                            for member in edge[1:]
                        ],
                    ]
                )
            new_edge = [edge[0], replace_argroles(edge[1], argroles)]
            new_edge += list(edge[2:])
            return Hyperedge(new_edge)
        return edge


def _remove_argroles(atom: Atom) -> Atom:
    parts = atom.atom_str.split("/")
    if len(parts) < 2:
        return atom
    role = parts[1].split(".")
    parts[1] = role[0]
    return Atom(
        "/".join(parts),
        tok_pos=atom.tok_pos,
        text_span=atom.text_span,
        extra_tok_pos=atom.extra_tok_pos,
    )


def insert_argrole(edge: Hyperedge, argrole: str, pos: int) -> Hyperedge:
    """Return a copy with *argrole* inserted at *pos* in the connector's roles."""
    if edge.atom:
        argroles = edge.argroles()
        argroles = argroles[:pos] + argrole + argroles[pos:]
        return replace_argroles(edge, argroles)
    else:
        st = edge.mtype()
        if st in {EdgeType.CONCEPT, EdgeType.RELATION}:
            new_edge = [insert_argrole(edge[0], argrole, pos)]
            new_edge += edge[1:]
            return Hyperedge(new_edge)
        elif st in {EdgeType.PREDICATE, EdgeType.BUILDER}:
            if _is_conjunction(edge):
                return Hyperedge(
                    [
                        edge[0],
                        *[
                            insert_argrole(member, argrole, pos)
                            if _carries_argroles(member)
                            else member
                            for member in edge[1:]
                        ],
                    ]
                )
            new_edge = [edge[0], insert_argrole(edge[1], argrole, pos)]
            new_edge += list(edge[2:])
            return Hyperedge(new_edge)
        return edge


def add_argument(
    edge: Hyperedge, arg: Hyperedge, argrole: str, pos: int | None = None
) -> Hyperedge:
    """Return a copy with *arg* and its *argrole* inserted at *pos*."""
    if pos is None:
        pos = len(edge) - 1
    new_edge = insert_argrole(edge, argrole, pos)
    combined = (*tuple(new_edge[: pos + 1]), arg, *tuple(new_edge[pos + 1 :]))
    return Hyperedge(combined)


def tok_pos_tree(edge: Hyperedge) -> Hyperedge:
    """Build a tok_pos parallel-tree Hyperedge mirroring *edge*'s structure.

    Each atom in the result holds the source token index of the corresponding
    atom in *edge* (``tok_pos`` if set, else ``-1`` for synthetic atoms).
    Suitable for serialisation as the ``tok_pos`` field of a parse-result
    JSONL row.
    """
    if edge.atom:
        return tok_pos_leaf(cast(Atom, edge))
    return Hyperedge(tuple(tok_pos_tree(c) for c in edge))


#############
# transform #
#############


def transform(
    edge: Hyperedge,
    origin_pattern: Hyperedge | str | list | tuple,
    target_pattern: Hyperedge | str | list | tuple,
    recursive: bool = True,
) -> Hyperedge:
    """Pattern-driven rewrite of *edge*.

    If ``origin_pattern`` matches *edge*, the edge is rewritten according to
    ``target_pattern`` using the variable bindings extracted from the match.
    If it does not match, the edge is returned unchanged.

    With ``{}`` argroles in the target, un-consumed arguments and argroles
    from the original edge at the matched (top) level are preserved alongside
    the target's. Without ``{}`` only what appears in the target is kept.

    Patterns must contain only named variables; anonymous wildcards
    (``*``, ``.``, ``(*)``, ``...``) and functional patterns (``var``, ``any``,
    ``atoms``, ``and``, ``not``, ...) raise ``ValueError``. The target's variables
    must be a subset of the origin's variables.

    By default the rewrite is applied recursively (depth-first, once per
    level). Pass ``recursive=False`` for a shallow rewrite.
    """
    origin = hedge(origin_pattern)
    target = hedge(target_pattern)
    _validate_transform_patterns(origin, target)
    return _transform_impl(edge, origin, target, recursive)


def _transform_impl(
    edge: Hyperedge,
    origin: Hyperedge,
    target: Hyperedge,
    recursive: bool,
) -> Hyperedge:
    from hyperbase.patterns import match_pattern

    if recursive and edge.not_atom:
        edge = Hyperedge(tuple(_transform_impl(c, origin, target, True) for c in edge))

    matches = match_pattern(edge, origin)
    if matches:
        edge = _instantiate(target, origin, edge, matches[0], top=True)
    return edge


def _validate_transform_patterns(origin: Hyperedge, target: Hyperedge) -> None:
    from hyperbase.patterns.checks import is_variable, is_wildcard

    for label, pattern in (("origin_pattern", origin), ("target_pattern", target)):
        if _contains_fun_pattern(pattern):
            raise ValueError(
                f"Functional patterns are not supported in {label}: {pattern}"
            )
        for atom in _walk_atoms(pattern):
            if is_wildcard(atom) and not is_variable(atom):
                raise ValueError(
                    f"Anonymous wildcard '{atom}' not allowed in {label}; "
                    f"use a named variable"
                )

    origin_vars = _collect_var_names(origin)
    target_vars = _collect_var_names(target)
    extra = target_vars - origin_vars
    if extra:
        raise ValueError(
            f"target_pattern uses variables not in origin_pattern: {sorted(extra)}"
        )


def _walk_atoms(edge: Hyperedge) -> Iterator[Atom]:
    if edge.atom:
        yield cast(Atom, edge)
    else:
        for child in edge:
            yield from _walk_atoms(child)


def _contains_fun_pattern(edge: Hyperedge) -> bool:
    from hyperbase.patterns.checks import is_fun_pattern

    if edge.atom:
        return False
    if is_fun_pattern(edge):
        return True
    return any(_contains_fun_pattern(c) for c in edge)


def _collect_var_names(pattern: Hyperedge) -> set[str]:
    from hyperbase.patterns.checks import is_variable, variable_name

    names: set[str] = set()
    for atom in _walk_atoms(pattern):
        if is_variable(atom):
            names.add(variable_name(atom))
    return names


def _find_var_atom(pattern: Hyperedge, name: str) -> Atom | None:
    from hyperbase.patterns.checks import is_variable, variable_name

    for atom in _walk_atoms(pattern):
        if is_variable(atom) and variable_name(atom) == name:
            return atom
    return None


def _strip_braces(s: str) -> str:
    if len(s) >= 2 and s[0] == "{" and s[-1] == "}":
        return s[1:-1]
    return s


def _atom_decoration_compatible(
    origin_parts: list[str], target_parts: list[str]
) -> bool:
    """True if origin and target atom decorations differ only in argroles."""
    o_role = origin_parts[1].split(".") if len(origin_parts) > 1 else [""]
    t_role = target_parts[1].split(".") if len(target_parts) > 1 else [""]
    if o_role[0] != t_role[0]:
        return False
    return origin_parts[2:] == target_parts[2:]


def _instantiate(
    target: Hyperedge,
    origin: Hyperedge,
    original: Hyperedge,
    bindings: dict[str, Hyperedge],
    top: bool,
) -> Hyperedge:
    from hyperbase.patterns.checks import is_variable

    if target.atom:
        if is_variable(target):
            return _substitute_var_atom(cast(Atom, target), origin, bindings)
        # Constant atom -- if a structurally-identical atom appears in the
        # original edge, inherit its source-position metadata so the rewrite
        # preserves tok_pos/text_span when the constant pin-points an atom
        # that survived the transform unchanged.
        return _attach_metadata_from_original(cast(Atom, target), original)

    if top and original.not_atom and target.argroles().startswith("{"):
        return _instantiate_with_preserve(target, origin, original, bindings)

    return Hyperedge(
        tuple(_instantiate(c, origin, original, bindings, top=False) for c in target)
    )


def _attach_metadata_from_original(target_atom: Atom, original: Hyperedge) -> Atom:
    """If an atom with the same root as ``target_atom`` exists in ``original``,
    return a copy that inherits its ``tok_pos``/``text_span``/``text``.
    Otherwise return ``target_atom`` as-is.
    """
    if target_atom.tok_pos is not None or target_atom.text_span is not None:
        return target_atom
    target_root = target_atom.root()
    for atom in _walk_origin_atoms(original):
        if atom.root() == target_root and (
            atom.tok_pos is not None or atom.text_span is not None
        ):
            return Atom(
                target_atom.atom_str,
                target_atom.parens,
                text=atom._text,
                tok_pos=atom.tok_pos,
                text_span=atom.text_span,
                extra_tok_pos=atom.extra_tok_pos,
            )
    return target_atom


def _walk_origin_atoms(edge: Hyperedge) -> Iterator[Atom]:
    if edge.atom:
        yield cast(Atom, edge)
    else:
        for c in edge:
            yield from _walk_origin_atoms(c)


def _substitute_var_atom(
    target_atom: Atom,
    origin: Hyperedge,
    bindings: dict[str, Hyperedge],
) -> Hyperedge:
    from hyperbase.patterns.checks import variable_name

    name = variable_name(target_atom)
    if name not in bindings:
        raise ValueError(f"Variable '{name}' has no binding in matched origin pattern")
    binding = bindings[name]
    target_parts = target_atom.parts()
    if len(target_parts) == 1:
        return binding

    if binding.atom:
        binding_atom = cast(Atom, binding)
        new_parts = [binding_atom.root(), *target_parts[1:]]
        return Atom(
            "/".join(p for p in new_parts if p),
            text=binding_atom._text,
            tok_pos=binding_atom.tok_pos,
            text_span=binding_atom.text_span,
            extra_tok_pos=binding_atom.extra_tok_pos,
        )

    origin_atom = _find_var_atom(origin, name)
    origin_parts = origin_atom.parts() if origin_atom else [name]

    if _atom_decoration_compatible(origin_parts, target_parts):
        # Type/namespace match: only argroles may differ. Apply via
        # replace_argroles, which plumbs to the connector's inner predicate.
        t_role = target_parts[1].split(".") if len(target_parts) > 1 else [""]
        target_argroles = t_role[1] if len(t_role) > 1 else ""
        o_role = origin_parts[1].split(".") if len(origin_parts) > 1 else [""]
        origin_argroles = o_role[1] if len(o_role) > 1 else ""
        if target_argroles == origin_argroles:
            return binding
        bare = _strip_braces(target_argroles)
        if bare == "":
            return binding
        return replace_argroles(binding, bare)

    # Type/namespace change requested. Try to descend through a modifier-style
    # nesting (e.g. ``(immediately/M by/Ta)``) where the binding's outer type
    # is inherited from a single inner atom: rewrite that inner atom in place.
    inner = binding.inner_atom()
    if inner.type() == binding.type():
        new_inner = Atom(
            "/".join(p for p in [inner.root(), *target_parts[1:]] if p),
            text=inner._text,
            tok_pos=inner.tok_pos,
            text_span=inner.text_span,
            extra_tok_pos=inner.extra_tok_pos,
        )
        return replace_atom(binding, inner, new_inner)

    raise ValueError(
        f"Cannot change type or namespace on non-atomic binding for "
        f"variable '{name}': origin {origin_parts} vs target {target_parts}"
    )


def _instantiate_with_preserve(
    target: Hyperedge,
    origin: Hyperedge,
    original: Hyperedge,
    bindings: dict[str, Hyperedge],
) -> Hyperedge:
    consumed = _consumed_arg_indices(original, origin, bindings)
    edge_argroles = original.argroles()
    if edge_argroles.startswith("{"):
        edge_argroles = edge_argroles[1:-1]

    args = list(original[1:])
    preserved_args = [args[i] for i in range(len(args)) if i not in consumed]
    preserved_argroles = "".join(
        edge_argroles[i]
        for i in range(min(len(edge_argroles), len(args)))
        if i not in consumed
    )

    new_children = [
        _instantiate(c, origin, original, bindings, top=False) for c in target
    ]
    final = Hyperedge((new_children[0], *preserved_args, *new_children[1:]))

    target_spec = _strip_braces(target.argroles())
    new_argroles = preserved_argroles + target_spec
    if new_argroles == "":
        return final
    return replace_argroles(final, new_argroles)


def _consumed_arg_indices(
    original_edge: Hyperedge,
    origin_pattern: Hyperedge,
    bindings: dict[str, Hyperedge],
) -> set[int]:
    from hyperbase.patterns import match_pattern

    consumed: set[int] = set()
    if origin_pattern.atom or original_edge.atom:
        return consumed

    args = list(original_edge[1:])
    for arg_pattern in origin_pattern[1:]:
        grounded = _ground_pattern(arg_pattern, bindings)
        for i, arg in enumerate(args):
            if i in consumed:
                continue
            if grounded is not None:
                if arg == grounded:
                    consumed.add(i)
                    break
            elif match_pattern(arg, arg_pattern):
                consumed.add(i)
                break
    return consumed


def _ground_pattern(
    pattern: Hyperedge, bindings: dict[str, Hyperedge]
) -> Hyperedge | None:
    """Substitute every variable in ``pattern`` with its binding.

    Returns the grounded edge, or ``None`` if any variable is unbound (in which
    case the caller should fall back to a structural match).
    """
    from hyperbase.patterns.checks import is_variable, variable_name

    if pattern.atom:
        if is_variable(pattern):
            name = variable_name(pattern)
            if name not in bindings:
                return None
            return bindings[name]
        return pattern
    children: list[Hyperedge] = []
    for child in pattern:
        sub = _ground_pattern(child, bindings)
        if sub is None:
            return None
        children.append(sub)
    return Hyperedge(tuple(children))


def _propagate_root_text(original: Hyperedge, result: Hyperedge) -> Hyperedge:
    """Carry the original root's source-text fingerprint onto a transform's
    result.

    Mutates ``result``'s ``_text``/``tokens`` in place (safe: the result is
    freshly constructed by the transform). When the original carries no
    source text or when ``result is original``, the result is returned
    unchanged. When the set of atom roots is unchanged, ``_text`` is
    preserved verbatim. Otherwise it is derived as the contiguous slice of
    the original text that spans the result atoms' ``text_span`` extents.
    """
    if result is original:
        return result
    if original.atom or result.atom:
        return result
    src_text = original.text
    if src_text is None:
        return result
    # The atoms' text_span offsets are absolute into the untrimmed sentence, so
    # span-based re-derivation must slice against the full buffer, not the
    # trimmed display text. Fall back to src_text for edges built without it.
    src_full = original._source_text or src_text

    orig_roots = sorted(a.root() for a in original.all_atoms())
    new_roots = sorted(a.root() for a in result.all_atoms())

    if orig_roots == new_roots:
        new_text: str | None = src_text
    else:
        new_text = _derive_text_from_spans(result, src_full)
        if new_text is None:
            return result

    object.__setattr__(result, "_text", new_text)
    if original.tokens is not None:
        object.__setattr__(result, "tokens", original.tokens)
    if original._source_text is not None:
        object.__setattr__(result, "_source_text", original._source_text)
    return result


def _derive_text_from_spans(edge: Hyperedge, source_text: str) -> str | None:
    spans = [atom.text_span for atom in edge.all_atoms() if atom.text_span is not None]
    if not spans:
        return None
    start = min(s[0] for s in spans)
    end = max(s[1] for s in spans)
    return source_text[start:end]
