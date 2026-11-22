# Semantic Hypergraph Notation

SH notation is based on these principles:

- The simplest SH structure is the atom, which typically corresponds to a single word and is also considered an hyperedge (e.g. `sky/C`).
- Atoms belong to one of six basic types: concept (`C`), predicate (`P`), modifier (`M`), builder (`B`), trigger (`T`) and conjunction (`J`).
- Atoms can be combined to form more complex structures, called hyperedges, for example: `(blue/M sky/C)`
- Non-atomic hyperedges can also be relations (`R`) and specifications (`S`).
- The first element of a non-atomic hyperedge is a connector, followed by arguments that can be atomic or non-atomic hyperedges. Only five types can be connectors: predicates (define relations), modifiers (modify anything), builders (combine two concepts), triggers (define specifiers) and conjunctions (combine anything).
- Predicates and builders have argument roles, which indicate the role of each argument following. Argument roles are encoded as characters following a dot, for example: `is/P.so`.
- Predicates have three possible argument roles: `s` (subject), `o` (object) and `x` (specification).
- Builders have two possible argument roles: `m` (main) and `a` (auxiliary).

This is enough to represent any sentence in natural language, for example "The sky is blue":

```
(is/P.so (the/M sky/C) blue/C)
```

SH notation offers two optional features: subtypes and namespaces.

**Subtypes** provide additional information about an atome type, for exemple `maria/Cp` indicates that this conceot is a proper noun. Unlike the main types, subtypes are meant to be arbitrarily extendable and can have any length, for example, we could define the subtype math and use it in a predicate such as: `union/Pmath`. SH natural language parsers are expected to produce single-character subtypes according to the tables provided below,

**Namespaces** allow us to distinguish atoms with the same root and type but that correspond to different things, for example: `paris/Cp/1` and `paris/Cp/2` to distinguish Paris (France) and Paris (Texas). They can also be used to distinguish the language from which an atom was extracted, for example: `ciel/Cc/fr`, `céu/Cc/pt` and `sky/Cc/en`. Like subtypes, namespaces are strings of lowercase alphanumeric characters of arbitrary length.

Then, the additional notational devices can be employed when useful. Of course, it is always possible to utilize full notation for machine tasks while presented a simplified version for human-friendliness.

## Hyperedge types

All valid semantic hyperedges are of one of the eight types shown in the table below. The first six types can be explicit (directly annotating an atomic hyperedge) or implicit (inferred from the types of the elements of the hyperedge). The last two types are always implicit.

| Code | Type | Purpose | Example |
|------|------|---------|---------|
| **Atomic or non-atomic** | | | |
| C | concept | Define atomic concepts | **apple/C** |
| P | predicate | Build relations | (**is/P.so** berlin/C nice/C) |
| M | modifier | Modify any other hyperedge type, including itself | (**the/M** shoes/C) |
| B | builder | Build concepts from concepts | (**of/B.ma** capital/C germany/C) |
| T | trigger | Build specifications | (**in/T** 1994/C) |
| J | conjunction | Define sequences of hyperedges | (**and/J** meat/C potatoes/C) |
| **Non-atomic only** | | | |
| R | relation | Express facts, statements, questions, orders, ... | **(is/P.so berlin/C nice/C)** |
| S | specifier | Relation specification (e.g. condition, time, ...) | **(in/T 1976/C)** |

## Type inference rules

The table below shows how implicit hyperedge types are inferred.

| Element types | Resulting type |
|---------------|----------------|
| (M x) | x |
| (B C C+) | C |
| (T [CR]) | S |
| (P [CRS]+) | P |
| (J x y+) | x |

We use the notation of regular expressions: the symbol `+` is used to denote one or more entities with the type that precedes it, while square brackets indicate several possibilities (for instance, `[CRS]+` means "at least one of any of C, R or S" types). `x` means any type: `(M x)` is of type `x`.

### Predicate argument roles

Predicates accept the three following argument roles:

- **s**: subject (at most one)
- **o**: object (at most one)
- **x**: specification (any number)

In the simplest terms: the subject is who or what does something, and the object is who or what it is done to. For example:

```
(plays/P.so maria/C chess/C)
```

In the previous case of:

(is/P.so (the/M sky/C) blue/C)

"the sky" is the subject, being assigned the property of "blue". These s/o pairs map to the typical dyadic relationships in knolwedge graphs, with the predicate playing the role of connection label:

maria (subject) ---[plays]---> chess (object)

the sky (subject) ---[is]---> blue (object)

Specifications then allow for further constraints and context in a relation, for example in "Maria plays chess in the afternoon":

```
(plays/P.sox maria/C chess/C (in/T (the/M afternoon/C)))
```

Specifications can be other relations, for example in "Maria plays chess when it rains":

```
(plays/P.sox maria/C chess/C (when/T (rains/P.o it/C)))
```

**Every argument filling the specification role (`x`) must be of type specifier (`S`).** Specifiers are produced by triggers (`(T [CR])` → `S`), so a specification is normally introduced by a trigger word, as in `(in/Tt ...)` or `(when/Tt ...)` above. When a specification has no natural trigger word in the surface text — for example a bare indirect object — the argument must still be turned into an `S` by enclosing it in the appropriate special trigger atom `_/T*/.` (see [Special atoms](#special-atoms)). For instance, "Maria gave Peter a book" has Peter as a recipient with no preposition:

```
(gave/P.sox maria/Cp book/Cc (_/Ti/. peter/Cp))
```

Here `(_/Ti/. peter/Cp)` is a specifier of indirect-object subtype, satisfying the requirement that the `x` argument be of type `S`.

#### Passive voice

Roles follow meaning, not grammar. The passive subject is what the action is done to, so it is the **object**; the actor, when the sentence names it, is the **subject**. The passive auxiliary and the agent preposition are passive-voice modifiers (`Mv`) on the predicate, so the voice stays visible in the parse:

```
"Israel was accused by journalists over the mission"
((was/Mv (by/Mv accused/Pv.sox)) journalists/Cc israel/Cp (over/Tr (the/Md mission/Cc)))
```

The agent preposition is the innermost modifier; auxiliaries and negation wrap it as usual (`(has/Mm (been/Mv built/Pv.o))`). Without an actor the predicate has no `s`. A passive with no auxiliary, as in a headline, has nothing to mark, but its roles are the same:

```
"Israel accused over Gaza mission"
(accused/Pv.ox israel/Cp (over/Tr (+/B.am/. gaza/Cp mission/Cc)))
```

The clitic of a reflexive passive is the voice modifier too: "se venden casas" is `((se/Mv venden/Pv.o) casas/Cc)`.

#### Specification or part of a concept?

A specification qualifies the relation (when, where, why the event happened). A prepositional phrase that qualifies a noun is part of that noun's concept instead, joined to it by a builder headed by the preposition. "Europe charges Google with market abuse in online shopping": the abuse is in online shopping, the charging is not.

```
(charges/Pv.sox europe/Cp google/Cp (with/Tr (in/Bp.ma (+/B.am/. market/Cc abuse/Cc) (+/B.am/. online/Ca shopping/Cc))))
```

A place inside a place belongs to the inner noun, even where the outer phrase places the event. "Police arrested him in his flat in Sacramento": the flat is in Sacramento.

```
(arrested/Pv.sox police/Cc him/Ci (in/Tl (his/Mp (in/Bp.ma flat/Cc sacramento/Cp))))
```

### Builders

In builders, the two argument roles are used to identify the main concept and the auxiliary concept

- **m**: main concept (exactly once)
- **a**: auxiliary concept (exactly once)

These codes are used to build strings, where each character corresponds to the parameter of the builder in the equivalent position. For example, consider the hyperedge:

```
(of/B.ma founder/C psychoanalysis/C)
```

The *ma* subpart indicates that the first concept following the builder should be considered a main concept, and the next one auxiliary. This defines an implicit taxonomical relation, in this case the "founder of psychoanalysis" is a type of "founder". In other words, a concept defined with a builder is a more specific type of the main concept.

Other examples: `(of/B.ma capital/C france/C)` is a type of `capital/C` and `(for/B.ma data/C asia/C)` is a type of `data/C`.

In the general case: `(x/B.ma y/C z/C)` is a subtype of `y/C`.

#### Adjectives and numbers

An attributive adjective is a concept (`Ca`) joined to what it qualifies by the generic compound builder, in surface order: "Russian leaders" is `(+/B.am/. russian/Ca leaders/Cc)`, "o setor agrícola" is `(o/Md (+/B.ma/. setor/Cc agrícola/Ca))`. So "a blue sky" and "the sky is blue" use the same concept, `blue/Ca`. A cardinal number is a concept too (`Cq`): "21 tracks" is `(+/B.am/. 21/Cq tracks/Cc)`, "two papers" `(+/B.am/. two/Cq papers/Cc)`. An ordinal is an adjective. A degree word stays on its adjective, `(+/B.am/. (very/Mg big/Ca) house/Cc)`; stacked qualifiers nest; a list of adjectives is one qualifier, `(+/B.am/. (,/Jx dried/Ca hollowed/Ca) gourd/Cc)`; adjectives joined by a hyphen form one, `(+/B.am/. (-/Bx.am iranian/Ca american/Ca) group/Cc)`.

Modifiers of a concept are the function words: determiners (`Md`), possessives (`Mp`), demonstratives (`Me`), interrogatives (`Mw`), negation (`Mn`), degree (`Mg`), and quantifiers that are not numbers (`Mq`: all, several, no). The determiner-like adjectives before their noun are determiners, `Md`: other, same, own, such, certain, various, and their forms in other languages (es *otro, mismo, propio, cierto, varios*, pt *outro, mesmo, próprio, certo, vários*, fr *autre, même, propre, certain, divers*, de *andere, selbe, eigene, gewisse, solche*): `(other/Md countries/Cc)`. After the noun these words describe (es "una noticia cierta") and are adjectives.

#### Symbols as connectors

The structural connectors `:/J/.` and `+/B.am/.` stand for a connector the text does not spell out. When the text does spell one, that symbol is the connector, on its own token. In a compound it is a hyphen, slash, colon or decimal point written flush against both neighbours: `(%2f/Bx.am mg/Cc dl/Cc)` for "mg/dl", `(-/Bx.am low/Ca density/Cc)` for "low-density". In a conjunction it is any punctuation written between the elements: an apposition or a comma list takes the comma, `(,/Jx obama/Cp (the/Md president/Cc))` for "Obama, the president", clauses joined by a semicolon take it. A list with a conjunction word is headed by the word, `(and/Jx red/Cc green/Cc blue/Cc)` for "red, green and blue", and its commas are left out.

## Subtypes

The following tables present the subtypes that SH semantic parsers are expected to produce.

### Concept

| Code | Subtype | Example |
|------|---------|---------|
| Cc | common | apple/Cc |
| Cp | proper | mary/Cp |
| Ci | pronoun | she/Ci |
| Cq | quantitative | 27/Cq |
| Ca | adjective | blue/Ca |
| Cd | determinant | some/Cd |
| Cw | interrogative / wh (nominal) | who/Cw, what/Cw, which/Cw |
| Ce | demonstrative pronoun | this/Ce, that/Ce |
| Cg | nominalized verb / gerund | swimming/Cg |
| Cx | unclassified | |

### Predicate

`Pv` is the default declarative verbal predicate. The mood/kind subtypes below take precedence when they apply; a predicate carries exactly one single-character subtype.

| Code | Subtype | Example |
|------|---------|---------|
| Pv | verbal (declarative, default) | is/Pv |
| Pi | interrogative | is/Pi (Is the sky blue?) |
| Pj | imperative / jussive | close/Pj (Close the door) |
| Pn | nominal / copular | non-verbal / copula-drop predicate |
| Pe | existential | there is/are |
| Px | unclassified | |

### Builder

| Code | Subtype | Example |
|------|---------|---------|
| Bp | genitive / relational | of/Bp.ma (capital of France) |
| Bm | partitive / measure | cup of coffee, slice of bread |
| Bx | unclassified | |

Appositives ("Obama, the president") are *not* builders: express them with a conjunction whose connector is the comma that separates them, e.g. `(,/Jx obama/Cp (the/Md president/Cc))`.

### Modifier

| Code | Subtype | Example |
|------|---------|---------|
| Md | determinant, and determiner-like adjectives (see Adjectives and numbers) | the/Md, other/Md |
| Ma | adjective: in parser output an attributive adjective is a `Ca` concept in a compound instead | |
| Mq | quantifier that is not a number (a number is a `Cq` concept) | all/Mq, several/Mq |
| Mm | modal / tense / auxiliary | will/Mm, has/Mm |
| Mv | passive voice (auxiliary, agent preposition, reflexive clitic) | was/Mv, by/Mv, se/Mv |
| Mb | adverbial / manner | quickly/Mb, carefully/Mb |
| Mg | degree / intensifier | very/Mg, more/Mg, too/Mg |
| Mn | negation | not/Mn |
| Mp | possessive | my/Mp |
| Me | demonstrative determiner | this/Me, that/Me |
| Mw | interrogative determiner | which/Mw, whose/Mw |
| Mx | unclassified | |

### Trigger

| Code | Subtype | Description | Example (EN) | Cross-lingual notes |
|------|---------|-------------|--------------|---------------------|
| Tt | temporal | situates event in time | when/Tt, after/Tt | DE *als/wenn*, PT *quando*, FR *quand/lorsque* |
| Tl | locative | situates event in space | in/Tl, where/Tl | covers static location & path; directionality disambiguated via Ts (source) vs Tl (goal) |
| Ti | indirect object | dative / recipient | to/Ti (gave to Mary) | DE dative, FR *à*, PT *a* |
| Ta | passive actor / agent | not used for passive agents, which are subjects (see [Passive voice](#passive-voice)) | | |
| Tb | beneficiary | for whose benefit | for/Tb (for him) | distinct from Tp (purpose); PT *para* is ambiguous Tb/Tp |
| Ts | source / ablative | origin, provenance | from/Ts, out of/Ts | DE *aus/von*, PT *de*, FR *de/depuis* |
| Tn | manner / means / instrument | how an action is performed | with/Tn (with a hammer), by/Tn (by force), carefully/Tn | conflates Latin ablative roles |
| Tw | comitative | accompaniment | with/Tw (with John) | |
| Tr | reference / topic | aboutness | about/Tr, regarding/Tr | JP は, DE *über/bezüglich*, PT *sobre/acerca de* |
| Tq | quantitative / measure | extent, degree, measure | by/Tq (by 5%), for/Tq (for 3 hours) | |
| Tv | privative / negative | absence, exclusion | without/Tv, lacking/Tv | DE *ohne*, PT *sem*, FR *sans* |
| Tf | conditional | hypothesis | if/Tf, unless/Tf | DE *wenn/falls*, PT *se*, FR *si* |
| Tc | causal | cause / reason | because/Tc, since/Tc | DE *weil/da*, PT *porque*, FR *parce que* |
| Tp | purpose / final | intended goal | to/Tp (in order to), so as to/Tp | distinct from To (result): purpose is intended, result is achieved |
| To | result / consecutive | achieved outcome | so that/To, such that/To | |
| Tg | concessive | counter-expectation | although/Tg, even though/Tg | DE *obwohl*, PT *embora*, FR *bien que* |
| Te | comparative | similarity / comparison | like/Te, as/Te, than/Te | |
| Td | declarative complementizer | introduces propositional argument | that/Td (I think that X) | optional in EN/PT, obligatory in DE *dass*, FR *que* |
| Tx | unclassified | | | |

### Pair conjunctions

Text enclosed in a pair of brackets or quotes is wrapped in a conjunction with a single argument, whose root spells both symbols (percent-encoded as usual): `(in/Tl (:/J/. coimbra/Cp (%28%29/Jx portugal/Cp)))` for "in Coimbra (Portugal)", `(as/Te (""/Jx (+/B.am/. red/Ca mary/Cp)))` for 'as "Red Mary"'. This is the one conjunction that may take a single argument. Any other is an error (`conj-2-args-min`), but a lesser one (severity 1) than a bracket, quote or other punctuation left as an atom where it does nothing (`dangling-pair-symbol`, `dangling-punctuation`, severity 0). The admissible pairs are `SYMBOL_PAIRS` in `hyperbase.parsers.vocabulary`.

### Multi-token atoms

An atom normally carries one token. Two kinds of atom may carry several:

- a pair atom spells its opening and closing symbols (`%28%29/Jx` over `(` and `)`);
- a number written across several tokens is a single quantitative concept spelling it as written: `-100,000/Cq` over `-` `100` `,` `000`, `134%2e34/Cq` over `134` `.` `34`. What counts as a number is `NUMBER_PATTERN` in `hyperbase.parsers.vocabulary`.

In a `tok_pos` tree such an atom's leaf lists all its tokens: `(3 (-1 4 ((5 7) 6)))` for "in Coimbra (Portugal)", `(1 0 (2 3 4 5))` for "temperature is -100,000". The tokens must spell the atom's root, and they are part of the text of every edge that holds the atom. A reader that wants one position per atom (`tok_pos_index`) gets the first.

## Special atoms

Special atoms are annotated with the reserved `.` namespace.

The machine-readable inventory of the atom types and special atoms below lives in `hyperbase.parsers.vocabulary`, and `hyperbase.parsers.correctness` checks every parse against it: an atom with a type outside those tables, or an atom in the reserved `.` namespace that is not one of the special atoms, is reported as a correctness failure. This stricter contract applies to *parser output* only — a hand-written or domain-specific hyperedge may still use any subtype it likes.

| Atom | Purpose | Example |
|------|---------|---------|
| +/B.am/., +/B.ma/. | Define compound nouns | (+/B.am/. alan/Cp turing/Cp) |
| :/J/. | Generic conjunction: nothing written between the elements | |

### Special trigger atoms

There is one special trigger atom per trigger subtype. Use them to turn a bare concept or relation into a specifier (`S`) when a specification argument (the `x` role of a predicate) has no natural trigger word in the surface text. The subtype is chosen to match the semantic role the specification plays.

| Atom | Subtype | Example |
|------|---------|---------|
| _/Tt/. | temporal | (_/Tt/. monday/Cc) |
| _/Tl/. | locative | (_/Tl/. berlin/Cp) |
| _/Ti/. | indirect object | (_/Ti/. peter/Cp) |
| _/Tb/. | beneficiary | (_/Tb/. him/Ci) |
| _/Ts/. | source / ablative | (_/Ts/. paris/Cp) |
| _/Tn/. | manner / means / instrument | (_/Tn/. hammer/Cc) |
| _/Tw/. | comitative | (_/Tw/. john/Cp) |
| _/Tr/. | reference / topic | (_/Tr/. politics/Cc) |
| _/Tq/. | quantitative / measure | (_/Tq/. (+/B.am/. 5/Cq percent/Cc)) |
| _/Tv/. | privative / negative | (_/Tv/. money/Cc) |
| _/Tf/. | conditional | (_/Tf/. (rains/Pv.s it/Ci)) |
| _/Tc/. | causal | (_/Tc/. rain/Cc) |
| _/Tp/. | purpose / final | (_/Tp/. safety/Cc) |
| _/To/. | result / consecutive | (_/To/. victory/Cc) |
| _/Tg/. | concessive | (_/Tg/. rain/Cc) |
| _/Te/. | comparative | (_/Te/. lion/Cc) |
| _/Td/. | declarative complementizer | (_/Td/. (won/Pv.s she/Ci)) |
| _/Tx/. | unclassified | (_/Tx/. thing/Cc) |
