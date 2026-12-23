# Patterns

Hyperbase implements language to define hyperedge patterns. These patterns are valid hyperedges themselves, and are defined with the help of special atoms: *wildcards* and *variables*. The former are useful for simple matching, while the latter allow for the extraction of specific parts of a hyperedge.

## Matching with wildcards

The basic wildcard is `*`. It matches any hyperedge. It allows for the definition of patterns like this:

```clojure
(plays/P.so * *)
```

Here's how it can be used to match hyperedges:

```python
from hyperbase import hedge
pattern = hedge("(plays/P.so * *)")
edge = hedge("(plays/P.so alice/C chess/C)")
edge.match(pattern)  # returns [{}]
edge = hedge("(likes/P.so alice/C chess/C)")
edge.match(pattern)  # returns []
```

Notice that, in the first case, a list with an empty dictionary is returned (`[{}]`) to indicate a match. We will see later how these dictionaries are used to return the values taken by pattern variables. In the second case the edge does not match the pattern, so an empty list is returned.

Since an empty list evaluates to False, this method can also be used as a boolean condition:

```python
from hyperbase import hedge
pattern = hedge("(plays/P.so * *)")
edge = hedge("(plays/P.so alice/C chess/C)")
if edge.match(pattern):
    print("match found")  # this is printed
else:
    print("no match")
```

There are two more wildcards:

- `.`, which only matches atoms.
- `(*)`, which only matches non-atomic hyperedges.

Furthermore, it is possible to specify types and roles in wildcards, as in any other atom. For example `*/C` only matches hyperedges of type concept. `(*/C)` only matches non-atomic hyperedges of type concept, and so on.

It is possible to specify the optional presence of further arguments with the special atom `...`, which simply indicates that any number (including zero) hyperedges may be present at that point. For instance:

```clojure
(plays/P * *)
```

does not match:

```clojure
(plays/P.sox alice/C chess/C (at/T (the/M club/C)))
```

but this pattern does:

```clojure
(plays/P * * ...)
```

## Type and subtype matching

If only a type but not a subtype is specified in the pattern, then any subtypes of the given type will match, as can be seen in this example:

```python
from hyperbase import hedge
pattern = hedge("(plays/P.so */C */C)")
edge = hedge("(plays/Pd.so alice/Cp chess/Cc)")
edge.match(pattern)  # returns [{}]
```

Even though the full types of `plays/Pd.so`, `alice/Cp` and `chess/Cc` are not specified in the pattern, they still match the more general corresponding atoms `plays/P.so` and `*/C`.

## Matching argroles

As we have seen, argroles can be specified in patterns. So:

```clojure
(plays/P.so * *)
```

matches:

```clojure
(plays/P.so alice/C chess/C)
```

but not:

```clojure
(plays/P.sox alice/C chess/C (at/T (the/M club/C)))
```

It is often desirable to match for the presence of a given set of argroles, independently of their respective positions, or of the presence of further argroles outside the set. This is indicated by surrounding with curly brackets the set of argroles that is to be matched in this way. For example:

```clojure
(is/P.{sc} * */C)
```

The above pattern would match both (independently of position):

```clojure
(is/P.so (the/M sky/C) blue/C)
(is/P.cs blue/C (the/M sky/C))
```

and also (independently of the presence of further argroles outside the set):

```clojure
(is/P.sox (the/M sky/C) blue/C (in/T (the/M morning/C)))
```

In fact, when specifying argroles, more often than not this is the behavior that is the most useful, because it allows for the matching of the participants of a relationship purely according to the role they play in it (subject, object, etc.).

Sometimes it is also desirable to explicitly forbid certain argument roles. This is achieved by indicating them after '-' in the argrole sequence. For example:

```clojure
(plays/P.{so}-x * *)
```

does not match:

```clojure
(plays/P.sox alice/C chess/C (at/T (the/M club/C)))
```

## Patterns with variables for information extraction

Let us introduce the concept of *variable*. Like a wildcard, a variable indicates a placeholder that can match a hyperedge, but can then be used to refer to that matched hyperedge. In SH representation, an atom label that starts with upper case represents a variable. For example: `PLAYER/C`. One can define perfectly valid hyperedges that include variables, as well as wildcards, so for example:

```clojure
(plays/P.{so} PLAYER/C *)
```

Then `edge.match(pattern)` can be used to apply patterns to edges. It works like this:

```python
from hyperbase import hedge
pattern = hedge("(plays/P.{so} PLAYER/C *)")
edge = hedge("(plays/P.so mary/C *)")
edge.match(pattern)  # [{"PLAYER": mary/C}]
```

So, `edge.match(pattern)` gives a list of dictionaries (one pattern can match the same edge in several ways). Each dictionary represents a match, and assigns values to the pattern variable(s).

## Functional patterns

More sophisticated patterns can be represented with the help of functional pattern expressions. These expressions are akin to function application in LISP-like languages, and take the general form:

```clojure
(functional-pattern-name argument_1 ...)
```

!!! note
    To simplify the notation, hyperbase applies the convention that an atom without a type annotation defaults to the conjunction type (`/J`). This means that any edge with a functional pattern connector can contain arguments of any other type and remain itself valid within the Semantic Hypergraph representation.

### Atoms

The `atoms` functional pattern matches any edge that contains all the atoms provided as arguments, at any depth:

```clojure
(atoms atom_1 ...)
```

For example this pattern:

```clojure
(atoms going/P)
```

would match the edge:

```clojure
(is/M (not/M going/P))
```

In the same vein, this pattern:

```clojure
(atoms not/M going/P)
```

would equally match the edge:

```clojure
(is/M (not/M going/P))
```

but not:

```clojure
(is/M going/P)
```

Furthermore, the atoms can define wildcards and all the pattern syntax specified above, for example:

```clojure
(atoms not/M */P)
```

### Var

The `var` functional pattern is used to specify a part of a pattern while also capturing it as a variable. It has the general form:

```clojure
(var pattern-edge variable-name)
```

This way, a complex expression such as the following can be captured in a variable:

```clojure
(var (atoms not/M (lemma be/P)) PREDICATE)
```

### Deep

The `deep` functional pattern matches an edge if the inner pattern matches the edge itself or any sub-edge at any nesting depth. It has the general form:

```clojure
(deep pattern)
```

For example, this pattern:

```clojure
(deep red/M)
```

would match any of:

```clojure
red/M
(red/M piano/C)
(the/M (red/M piano/C))
```

The inner pattern can itself be a functional pattern. For instance:

```clojure
(deep (any piano/C (grand/M piano/C)))
```

matches any edge that contains `piano/C` or `(grand/M piano/C)` anywhere within it.

When the inner pattern contains a variable, `deep` returns one result dictionary for each distinct binding. Matching `(deep COLOR/M)` against `(the/M (red/M piano/C))` produces two results, with `COLOR` bound to `the/M` and `red/M` respectively.

### And, or, not

Three functional patterns combine other patterns logically. They can be nested in each other and used wherever a pattern can, including as arguments or connectors of a larger pattern.

The `and` functional pattern matches an edge if every one of its patterns matches that edge:

```clojure
(and pattern_1 ...)
```

The `or` functional pattern matches an edge if one of its patterns does. The patterns are tried in order, and the first one that matches provides the result:

```clojure
(or pattern_1 ...)
```

The `not` functional pattern takes a single pattern, and matches an edge if that pattern does not:

```clojure
(not pattern)
```

`not` is mostly useful to add negative conditions to other logical patterns. For example, this pattern matches relations where someone says something, provided that the relation mentions `mary/C` and contains no `not/M` anywhere:

```clojure
(and (says/P.{so} * *) (atoms mary/C) (not (deep not/M)))
```

Variables can be used inside `and` and `or`, and are assigned as usual. With `and`, the variables of all the patterns end up in the same result dictionary:

```python
from hyperbase import hedge
pattern = hedge("(and (says/P.{so} WHO/C *) (says/P.{so} * WHAT/C))")
edge = hedge("(says/P.so mary/C hello/C)")
edge.match(pattern)  # [{"WHO": mary/C, "WHAT": hello/C}]
```

A `not` never assigns variables: whatever its pattern could capture belongs to a match that must not exist.

!!! note
    When a logical pattern is used as the connector of a larger pattern, as in `((or says/P.{so} claims/P.{so}) * *)`, the argument roles of the larger pattern are read from the first pattern it contains.

### Next, near

Two functional patterns match over a sequence of edges, such as the sentences of a text in reading order. They hold two patterns or more, and each of their patterns matches one edge of the sequence, in the order given: every pattern matches a later edge than the one before it.

The `next` functional pattern matches consecutive edges: each pattern matches the edge right after the one before it:

```clojure
(next pattern_1 pattern_2 ...)
```

The `near` functional pattern lets the edges be apart: every pattern after the first matches within three edges of the first pattern's edge. A number after `near` sets another reach:

```clojure
(near pattern_1 pattern_2 ...)
(near5 pattern_1 pattern_2 ...)
```

A single edge never matches these patterns, so they are matched with `match_sequence`, which takes the edges in order:

```python
from hyperbase import hedge
from hyperbase.patterns import match_sequence

edges = [
    hedge("(has/P.so (the/M city/C) (a/M problem/C))"),
    hedge("(is/P.sc (the/M weather/C) nice/Ca)"),
    hedge("(proposes/P.so (the/M mayor/C) (a/M plan/C))"),
]
pattern = "(near (has/P.{so} * PROBLEM/C) (proposes/P.{so} WHO/C PLAN/C))"
for match in match_sequence(edges, pattern):
    print(match.at, match.variables, match.where)
# (0, 2) {"PROBLEM": (a/M problem/C), "WHO": (the/M mayor/C), "PLAN": (a/M plan/C)}
#        {"PROBLEM": 0, "WHO": 2, "PLAN": 2}
```

Each match gives the index of the edge each pattern matched (`at`), the variables of all the patterns, and the index of the edge each variable was bound on (`where`). There is one match per edge the first pattern matches, on the earliest later edges that fit. A variable named by two of the patterns keeps the value of the first that binds it.

`next` and `near` are a pattern's outermost function: inside another pattern they match nothing. `match_sequence` also takes any other pattern, and matches it on each edge by itself.
