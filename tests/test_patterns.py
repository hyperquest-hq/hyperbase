import unittest

import pytest

from hyperbase import hedge
from hyperbase.patterns import (
    common_pattern,
    match_pattern,
    match_sequence,
    merge_patterns,
    sequence_pattern,
)
from hyperbase.patterns import sequence as seq
from hyperbase.patterns.combine import more_general


class TestPatterns(unittest.TestCase):
    def test_is_wildcard1(self):
        assert not hedge("thing/C").is_wildcard()

    def test_is_wildcard2(self):
        assert hedge("*/C").is_wildcard()

    def test_is_wildcard3(self):
        assert hedge("./M").is_wildcard()

    def test_is_wildcard4(self):
        assert hedge("...").is_wildcard()

    def test_is_wildcard5(self):
        assert hedge("VARIABLE/C").is_wildcard()

    def test_is_wildcard6(self):
        assert hedge("*VARIABLE/C").is_wildcard()

    def test_is_wildcard7(self):
        assert not hedge("go/Pd.so").is_wildcard()

    def test_is_wildcard8(self):
        assert not hedge("go/Pd.{so}").is_wildcard()

    def test_is_wildcard9(self):
        assert not hedge("(is/P.sc */M */Cn.s)").is_wildcard()

    def test_is_pattern1(self):
        assert not hedge("('s/Bp.am zimbabwe/M economy/Cn.s)").is_pattern()

    def test_is_pattern2(self):
        assert hedge("('s/Bp.am * economy/Cn.s)").is_pattern()

    def test_is_pattern3(self):
        assert hedge("('s/Bp.am * ...)").is_pattern()

    def test_is_pattern4(self):
        assert not hedge("thing/C").is_pattern()

    def test_is_pattern5(self):
        assert hedge("(*)").is_pattern()

    def test_is_pattern6(self):
        assert not hedge("go/Pd.so").is_pattern()

    def test_is_pattern7(self):
        assert hedge("go/Pd.{so}").is_pattern()

    def test_is_pattern8(self):
        assert not hedge("(is/P.sc x/C y/Cn.s)").is_pattern()

    def test_is_pattern9(self):
        assert hedge("(is/P.{sc} x/C y/Cn.s)").is_pattern()

    def test_match_pattern_simple1(self):
        assert match_pattern("(a b)", "(a b)") == [{}]

    def test_match_pattern_simple2(self):
        assert match_pattern("(a b)", "(a a)") == []

    def test_match_pattern_wildcard1(self):
        assert match_pattern(
            "(is/Pd hyperbase/Cp.s great/C)", "(is/Pd hyperbase/Cp.s *X)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_wildcard2(self):
        assert match_pattern(
            "(is/Pd hyperbase/Cp.s great/C)", "(is/Pd hyperbase/Cp.s *)"
        ) == [{}]

    def test_match_pattern_wildcard3(self):
        assert (
            match_pattern(
                "(was/Pd hyperbase /Cp.s great/C)", "(is/Pd hyperbase/Cp.s *X)"
            )
            == []
        )

    def test_match_pattern_atomic_wildcard1(self):
        assert match_pattern(
            "(is/Pd hyperbase/Cp.s great/C)", "(is/Pd hyperbase/Cp.s .PROP)"
        ) == [{"PROP": hedge("great/C")}]

    def test_match_pattern_atomic_wildcard2(self):
        assert match_pattern(
            "(is/Pd hyperbase/Cp.s great/C)", "(is/Pd hyperbase/Cp.s .)"
        ) == [{}]

    def test_match_pattern_atomic_wildcard3(self):
        assert (
            match_pattern(
                "(was/Pd hyperbase/Cp.s great/C)", "(is/Pd hyperbase/Cp.s .PROP)"
            )
            == []
        )

    def test_match_pattern_atomic_wildcard4(self):
        assert (
            match_pattern(
                "(is/Pd hyperbase/Cp.s (fairly/M great/C))",
                "(is/Pd hyperbase/Cp.s .PROP)",
            )
            == []
        )

    def test_match_pattern_bare_main_type_matches_long_subtype(self):
        assert match_pattern("(is/Pd john/Cmath rich/C)", "(is/Pd */C rich/C)") == [{}]

    def test_match_pattern_bare_main_type_matches_short_subtype(self):
        assert match_pattern("(is/Pd john/Cp.s rich/C)", "(is/Pd */C rich/C)") == [{}]

    def test_match_pattern_exact_subtype_matches(self):
        assert match_pattern("(is/Pd john/Cm rich/C)", "(is/Pd */Cm rich/C)") == [{}]

    def test_match_pattern_short_subtype_does_not_match_long(self):
        assert match_pattern("(is/Pd john/Cmath rich/C)", "(is/Pd */Cm rich/C)") == []

    def test_match_pattern_long_subtype_exact_match(self):
        assert match_pattern("(is/Pd john/Cmath rich/C)", "(is/Pd */Cmath rich/C)") == [
            {}
        ]

    def test_match_pattern_long_subtype_does_not_match_other_long(self):
        assert (
            match_pattern("(is/Pd john/Cmath rich/C)", "(is/Pd */Cmusic rich/C)") == []
        )

    def test_match_pattern_non_atomic_wildcard1(self):
        assert match_pattern(
            "(is/Pd hyperbase/Cp.s (fairly/M great/C))", "(is/Pd hyperbase/Cp.s (PROP))"
        ) == [{"PROP": hedge("(fairly/M great/C)")}]

    def test_match_pattern_non_atomic_wildcard2(self):
        assert match_pattern(
            "(is/Pd hyperbase/Cp.s (fairly/M great/C))", "(is/Pd hyperbase/Cp.s (*))"
        ) == [{}]

    def test_match_pattern_non_atomic_wildcard3(self):
        assert (
            match_pattern(
                "(was/Pd hyperbase/Cp.s (fairly/M great/C))",
                "(is/Pd hyperbase/Cp.s (PROP))",
            )
            == []
        )

    def test_match_pattern_non_atomic_wildcard4(self):
        assert (
            match_pattern(
                "(is/Pd hyperbase/Cp.s great/C)", "(is/Pd hyperbase/Cp.s (PROP))"
            )
            == []
        )

    def test_match_pattern_open_ended1(self):
        assert match_pattern(
            "(is/Pd hyperbase/Cp.s great/C)", "(is/Pd hyperbase/Cp.s *X ...)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_open_ended2(self):
        assert match_pattern(
            "(is/Pd hyperbase/Cp.s great/C)", "(is/Pd hyperbase/Cp.s * ...)"
        ) == [{}]

    def test_match_pattern_open_ended3(self):
        assert (
            match_pattern(
                "(was/Pd hyperbase /Cp.s great/C)", "(is/Pd hyperbase/Cp.s *X ...)"
            )
            == []
        )

    def test_match_pattern_open_ended4(self):
        assert match_pattern("(is/Pd hyperbase/Cp.s great/C)", "(is/Pd .OBJ ...)") == [
            {"OBJ": hedge("hyperbase/Cp.s")}
        ]

    def test_match_pattern_open_ended5(self):
        assert match_pattern("(is/Pd hyperbase/Cp.s great/C)", "(is/Pd .OBJ)") == []

    def test_match_pattern_argroles1(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.sc hyperbase/Cp.s *X)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles2(self):
        assert match_pattern(
            "(is/Pd.cs great/C hyperbase/Cp.s)", "(is/Pd.{sc} hyperbase/Cp.s *X)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles3(self):
        assert (
            match_pattern(
                "(is/Pd.sc hyperbase/Cp.s great/C)",
                "(is/Pd.{scx} hyperbase/Cp.s *X *Y)",
            )
            == []
        )

    def test_match_pattern_argroles4(self):
        assert match_pattern(
            "(is/Pd.xcs today/C great/C hyperbase/Cp.s)",
            "(is/Pd.{sc} hyperbase/Cp.s *X ...)",
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles5(self):
        assert match_pattern(
            "(is/Pd.xcs today/C great/C hyperbase/Cp.s)",
            "(is/Pd.{sc} hyperbase/Cp.s *X)",
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles6(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.{sc} hyperbase/Cp.s *)"
        ) == [{}]

    def test_match_pattern_argroles7(self):
        assert (
            match_pattern(
                "(was/Pd.sc hyperbase /Cp.s great/C)", "(is/Pd.{sc} hyperbase/Cp.s *X)"
            )
            == []
        )

    def test_match_pattern_argroles8(self):
        assert (
            match_pattern(
                "(is/Pd.sc hyperbase/Cp.s great/C)", "(+/Pd.{sc} hyperbase/Cp.s *X)"
            )
            == []
        )

    def test_match_pattern_argroles_ordered1(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.sc hyperbase/Cp.s *X)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_ordered2(self):
        assert (
            match_pattern(
                "(is/Pd.cs great/C hyperbase/Cp.s)", "(is/Pd.sc hyperbase/Cp.s *X)"
            )
            == []
        )

    def test_match_pattern_argroles_ordered3(self):
        assert (
            match_pattern(
                "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.scx hyperbase/Cp.s *X *Y)"
            )
            == []
        )

    def test_match_pattern_argroles_ordered4(self):
        assert (
            match_pattern(
                "(is/Pd.xcs today/C great/C hyperbase/Cp.s)",
                "(is/Pd.sc hyperbase/Cp.s *X ...)",
            )
            == []
        )

    def test_match_pattern_argroles_ordered5(self):
        assert (
            match_pattern(
                "(is/Pd.xcs today/C great/C hyperbase/Cp.s)",
                "(is/Pd.sc hyperbase/Cp.s *X)",
            )
            == []
        )

    def test_match_pattern_argroles_ordered6(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.sc hyperbase/Cp.s *)"
        ) == [{}]

    def test_match_pattern_argroles_ordered7(self):
        assert (
            match_pattern(
                "(was/Pd.sc hyperbase /Cp.s great/C)", "(is/Pd.sc hyperbase/Cp.s *X)"
            )
            == []
        )

    def test_match_pattern_argroles_ordered8(self):
        assert (
            match_pattern(
                "(is/Pd.sc hyperbase/Cp.s great/C)", "(+/Pd.sc hyperbase/Cp.s *X)"
            )
            == []
        )

    def test_match_pattern_argroles_vars(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.{sc} hyperbase/Cp.s PROP)"
        ) == [{"PROP": hedge("great/C")}]

    def test_match_pattern_argroles_vars1(self):
        assert match_pattern(
            "(is/Pd.cs great/C hyperbase/Cp.s)", "(is/Pd.{sc} hyperbase/Cp.s X)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_vars2(self):
        assert (
            match_pattern(
                "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.{scx} hyperbase/Cp.s X Y)"
            )
            == []
        )

    def test_match_pattern_argroles_vars3(self):
        assert match_pattern(
            "(is/Pd.xcs today/C great/C hyperbase/Cp.s)",
            "(is/Pd.{sc} hyperbase/Cp.s X ...)",
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_vars4(self):
        assert match_pattern(
            "(is/Pd.xcs today/C great/C hyperbase/Cp.s)",
            "(is/Pd.{sc} hyperbase/Cp.s X)",
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_vars5(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.{sc} hyperbase/Cp.s XYZ)"
        ) == [{"XYZ": hedge("great/C")}]

    def test_match_pattern_argroles_vars6(self):
        assert (
            match_pattern(
                "(was/Pd.sc hyperbase /Cp.s great/C)", "(is/Pd.{sc} hyperbase/Cp.s X)"
            )
            == []
        )

    def test_match_pattern_argroles_unknown(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C)",
            "(is/Pd.{sc} hyperbase/Cp.s PROP ...)",
        ) == [{"PROP": hedge("great/C")}]

    def test_match_pattern_argroles_unknown1(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C)",
            "(is/Pd.{sc} hyperbase/Cp.s PROP EXTRA)",
        ) == [{"PROP": hedge("great/C"), "EXTRA": hedge("today/C")}]

    def test_match_pattern_argroles_unknown2(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/Pd.{sc} hyperbase/Cp.s PROP EXTRA)",
        ) == [
            {"PROP": hedge("great/C"), "EXTRA": hedge("today/C")},
            {"PROP": hedge("great/C"), "EXTRA": hedge("(after/J x/C)")},
        ]

    def test_match_pattern_argroles_unknown3(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/Pd.{sc} hyperbase/Cp.s PROP EXTRA ...)",
        ) == [
            {"PROP": hedge("great/C"), "EXTRA": hedge("today/C")},
            {"PROP": hedge("great/C"), "EXTRA": hedge("(after/J x/C)")},
        ]

    def test_match_pattern_argroles_unknown4(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/Pd.{sc} hyperbase/Cp.s PROP (EXTRA1) EXTRA2)",
        ) == [
            {
                "PROP": hedge("great/C"),
                "EXTRA1": hedge("(after/J x/C)"),
                "EXTRA2": hedge("today/C"),
            }
        ]

    def test_match_pattern_argroles_unknown5(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C (after/J x/C) today/C)",
            "(is/Pd.{sc} hyperbase/Cp.s PROP (EXTRA1) EXTRA2)",
        ) == [
            {
                "PROP": hedge("great/C"),
                "EXTRA1": hedge("(after/J x/C)"),
                "EXTRA2": hedge("today/C"),
            }
        ]

    def test_match_pattern_repeated_vars1(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/P hyperbase/Cp.s PROP EXTRA EXTRA)",
        ) == [
            {
                "PROP": hedge("great/C"),
                "EXTRA": hedge("(list/J/. today/C (after/J x/C))"),
            }
        ]

    def test_match_pattern_repeated_vars2(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C today/C)",
            "(is/P hyperbase/Cp.s PROP EXTRA EXTRA)",
        ) == [{"PROP": hedge("great/C"), "EXTRA": hedge("(list/J/. today/C today/C)")}]

    def test_match_pattern_argroles_repeated_vars1(self):
        assert match_pattern(
            "(is/Pd.scxx hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/Pd.{scxx} hyperbase/Cp.s PROP EXTRA EXTRA)",
        ) == [
            {
                "EXTRA": hedge("(list/J/. today/C (after/J x/C))"),
                "PROP": hedge("great/C"),
            },
            {
                "EXTRA": hedge("(list/J/. (after/J x/C) today/C)"),
                "PROP": hedge("great/C"),
            },
        ]

    def test_match_pattern_argroles_repeated_vars2(self):
        assert match_pattern(
            "(is/Pd.scxx hyperbase/Cp.s great/C today/C today/C)",
            "(is/Pd.{scxx} hyperbase/Cp.s PROP EXTRA EXTRA)",
        ) == [{"PROP": hedge("great/C"), "EXTRA": hedge("(list/J/. today/C today/C)")}]

    def test_match_pattern_repeated_vars_external1(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C)",
            "(is/P hyperbase/Cp.s PROP EXTRA)",
            curvars={"PROP": hedge("great/C")},
        ) == [{"PROP": hedge("(list/J/. great/C great/C)"), "EXTRA": hedge("today/C")}]

    def test_match_pattern_repeated_vars_external2(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C)",
            "(is/P hyperbase/Cp.s PROP EXTRA)",
            curvars={"PROP": hedge("abc/C")},
        ) == [{"PROP": hedge("(list/J/. abc/C great/C)"), "EXTRA": hedge("today/C")}]

    def test_match_pattern_argroles_repeated_var_external1(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C)",
            "(is/Pd.{scx} hyperbase/Cp.s PROP EXTRA)",
            curvars={"PROP": hedge("great/C")},
        ) == [{"PROP": hedge("(list/J/. great/C great/C)"), "EXTRA": hedge("today/C")}]

    def test_match_pattern_argroles_repeated_vars_external2(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C)",
            "(is/P.{sc} hyperbase/Cp.s PROP EXTRA)",
            curvars={"PROP": hedge("abc/C")},
        ) == [{"EXTRA": hedge("today/C"), "PROP": hedge("(list/J/. abc/C great/C)")}]

    def test_match_pattern_deep1(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/P hyperbase/Cp.s PROP EXTRA (after/J X))",
        ) == [{"PROP": hedge("great/C"), "EXTRA": hedge("today/C"), "X": hedge("x/C")}]

    def test_match_pattern_deep2(self):
        assert (
            match_pattern(
                "(is/P hyperbase/Cp.s great/C today/C (after/J x/C))",
                "(is/P hyperbase/Cp.s PROP EXTRA (before/J X))",
            )
            == []
        )

    def test_match_pattern_deep3(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/P hyperbase/Cp.s PROP EXTRA (after/J EXTRA))",
        ) == [{"PROP": hedge("great/C"), "EXTRA": hedge("(list/J/. today/C x/C)")}]

    def test_match_pattern_deep4(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C x/C (after/J x/C))",
            "(is/P hyperbase/Cp.s PROP X (after/J X))",
        ) == [{"PROP": hedge("great/C"), "X": hedge("(list/J/. x/C x/C)")}]

    def test_match_pattern_deep5(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C x/C (after/J x/C))",
            "(is/P hyperbase/Cp.s PROP X (after/J X))",
            curvars={"X": hedge("x/C")},
        ) == [{"PROP": hedge("great/C"), "X": hedge("(list/J/. x/C x/C x/C)")}]

    def test_match_pattern_deep6(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C x/C (after/J x/C))",
            "(is/P hyperbase/Cp.s PROP X (after/J X))",
            curvars={"X": hedge("y/C")},
        ) == [{"PROP": hedge("great/C"), "X": hedge("(list/J/. y/C x/C x/C)")}]

    def test_match_pattern_argroles_deep1(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/Pd.{sc} hyperbase/Cp.s PROP EXTRA (after/J X))",
        ) == [{"PROP": hedge("great/C"), "EXTRA": hedge("today/C"), "X": hedge("x/C")}]

    def test_match_pattern_argroles_deep2(self):
        assert (
            match_pattern(
                "(is/Pd.scx hyperbase/Cp.s great/C today/C (after/J x/C))",
                "(is/Pd.{sc} hyperbase/Cp.s PROP EXTRA (before/J X))",
            )
            == []
        )

    def test_match_pattern_argroles_deep3(self):
        assert match_pattern(
            "(is/Pd.scxx hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/Pd.{scxx} hyperbase/Cp.s PROP EXTRA (after/J EXTRA))",
        ) == [{"EXTRA": hedge("(list/J/. today/C x/C)"), "PROP": hedge("great/C")}]

    def test_match_pattern_argroles_deep4(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C x/C (after/J x/C))",
            "(is/Pd.{sc} hyperbase/Cp.s PROP X (after/J X))",
        ) == [{"PROP": hedge("great/C"), "X": hedge("(list/J/. x/C x/C)")}]

    def test_match_pattern_argroles_deep5(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C x/C (after/J x/C))",
            "(is/Pd.{sc} hyperbase/Cp.s PROP X (after/J X))",
            curvars={"X": hedge("x/C")},
        ) == [{"PROP": hedge("great/C"), "X": hedge("(list/J/. x/C x/C x/C)")}]

    def test_match_pattern_argroles_deep6(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C x/C (after/J x/C))",
            "(is/Pd.{sc} hyperbase/Cp.s PROP X (after/J X))",
            curvars={"X": hedge("y/C")},
        ) == [{"PROP": hedge("great/C"), "X": hedge("(list/J/. y/C x/C x/C)")}]

    def test_match_pattern_argroles_multiple_results1(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/Pd.{sc} hyperbase/Cp.s PROP EXTRA ...)",
        ) == [
            {"PROP": hedge("great/C"), "EXTRA": hedge("today/C")},
            {"PROP": hedge("great/C"), "EXTRA": hedge("(after/J x/C)")},
        ]

    def test_match_pattern_argroles_multiple_results2(self):
        assert match_pattern(
            "(is/Pd.sscxx i/C hyperbase/Cp.s great/C today/C x/C)",
            "(is/Pd.{sc} hyperbase/Cp.s PROP EXTRA ...)",
        ) == [
            {"PROP": hedge("great/C"), "EXTRA": hedge("i/C")},
            {"PROP": hedge("great/C"), "EXTRA": hedge("today/C")},
            {"PROP": hedge("great/C"), "EXTRA": hedge("x/C")},
        ]

    def test_match_pattern_argroles_exclusions1(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.sc-x hyperbase/Cp.s X ...)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_exclusions2(self):
        assert (
            match_pattern(
                "(is/Pd.scx hyperbase/Cp.s great/C today/J)",
                "(is/Pd.sc-x hyperbase/Cp.s X ...)",
            )
            == []
        )

    def test_match_pattern_argroles_exclusions3(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.sc-s hyperbase/Cp.s X ...)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_exclusions4(self):
        assert (
            match_pattern(
                "(is/Pd.sc i/Cp.s hyperbase/Cp.s great/C)",
                "(is/Pd.sc-s hyperbase/Cp.s X ...)",
            )
            == []
        )

    def test_match_pattern_argroles_optionals1(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(is/Pd.{sc,x} X Y Z)"
        ) == [{"X": hedge("hyperbase/Cp.s"), "Y": hedge("great/C")}]

    def test_match_pattern_argroles_optionals2(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/J)", "(is/Pd.{sc,x} X Y Z)"
        ) == [
            {"X": hedge("hyperbase/Cp.s"), "Y": hedge("great/C"), "Z": hedge("today/J")}
        ]

    def test_match_pattern_no_partial_on_structural_mismatch(self):
        # The role is filled in the edge but no edge item is structurally
        # compatible with the pattern at that role: pattern wants a non-atom
        # `(Y/Ta Z)` for the x role, edge has the atom `by/Ta` there. This
        # must be a hard no-match, NOT a partial binding for the connector.
        assert (
            match_pattern(
                "((had/Mm done/Pd.ox) (the/Md task) by/Ta)",
                "(X/P.{x} (Y/Ta Z))",
            )
            == []
        )

    # [] ordered subsequence brackets -- is_pattern detection

    def test_is_pattern_brackets1(self):
        assert hedge("go/Pd.[so]").is_pattern()

    def test_is_pattern_brackets2(self):
        assert hedge("go/Pd.{[so]x}").is_pattern()

    def test_is_pattern_brackets3(self):
        assert hedge("(go/Pd.[so] x/C y/C)").is_pattern()

    # [] ordered subsequence brackets -- inside {}

    def test_match_pattern_argroles_brackets1(self):
        """[so] in {}: s,o must be contiguous in order, x anywhere"""
        assert match_pattern(
            "(is/Pd.sox hyperbase/Cp.s great/C today/C)",
            "(is/Pd.{[so]x} hyperbase/Cp.s *X *Y)",
        ) == [{"X": hedge("great/C"), "Y": hedge("today/C")}]

    def test_match_pattern_argroles_brackets2(self):
        """[so] in {}: x can appear before the [so] group"""
        assert match_pattern(
            "(is/Pd.xso today/C hyperbase/Cp.s great/C)",
            "(is/Pd.{[so]x} hyperbase/Cp.s *X *Y)",
        ) == [{"X": hedge("great/C"), "Y": hedge("today/C")}]

    def test_match_pattern_argroles_brackets3(self):
        """[so] in {}: fails when s,o are not contiguous (s_x_o)"""
        assert (
            match_pattern(
                "(is/Pd.sxo hyperbase/Cp.s today/C great/C)",
                "(is/Pd.{[so]x} hyperbase/Cp.s *X *Y)",
            )
            == []
        )

    def test_match_pattern_argroles_brackets4(self):
        """[so] in {}: fails when s,o are in wrong order (os)"""
        assert (
            match_pattern(
                "(is/Pd.osx great/C hyperbase/Cp.s today/C)",
                "(is/Pd.{[so]x} hyperbase/Cp.s *X *Y)",
            )
            == []
        )

    def test_match_pattern_argroles_brackets5(self):
        """[so] in {}: fails when required role x is missing"""
        assert (
            match_pattern(
                "(is/Pd.so hyperbase/Cp.s great/C)",
                "(is/Pd.{[so]x} hyperbase/Cp.s *X *Y)",
            )
            == []
        )

    def test_match_pattern_argroles_brackets6(self):
        """[so] in {}: extra roles are allowed"""
        assert match_pattern(
            "(is/Pd.xsoy today/C hyperbase/Cp.s great/C extra/C)",
            "(is/Pd.{[so]x} hyperbase/Cp.s *X *Y)",
        ) == [{"X": hedge("great/C"), "Y": hedge("today/C")}]

    def test_match_pattern_argroles_brackets7(self):
        """larger bracket group [sor]"""
        assert match_pattern(
            "(is/Pd.sorx hyperbase/Cp.s great/C extra/C today/C)",
            "(is/Pd.{[sor]x} hyperbase/Cp.s *O *R *X)",
        ) == [{"O": hedge("great/C"), "R": hedge("extra/C"), "X": hedge("today/C")}]

    def test_match_pattern_argroles_brackets8(self):
        """larger bracket group [sor] fails when not contiguous"""
        assert (
            match_pattern(
                "(is/Pd.soxr hyperbase/Cp.s great/C today/C extra/C)",
                "(is/Pd.{[sor]x} hyperbase/Cp.s *O *R *X)",
            )
            == []
        )

    def test_match_pattern_argroles_brackets9(self):
        """multiple bracket groups [so][xr]"""
        assert match_pattern(
            "(is/Pd.soxr hyperbase/Cp.s great/C today/C extra/C)",
            "(is/Pd.{[so][xr]} hyperbase/Cp.s *O *X *R)",
        ) == [{"O": hedge("great/C"), "X": hedge("today/C"), "R": hedge("extra/C")}]

    def test_match_pattern_argroles_brackets10(self):
        """multiple bracket groups can appear in any order"""
        assert match_pattern(
            "(is/Pd.xrso today/C extra/C hyperbase/Cp.s great/C)",
            "(is/Pd.{[so][xr]} hyperbase/Cp.s *O *X *R)",
        ) == [{"O": hedge("great/C"), "X": hedge("today/C"), "R": hedge("extra/C")}]

    def test_match_pattern_argroles_brackets11(self):
        """multiple bracket groups: fails when one group is not contiguous"""
        assert (
            match_pattern(
                "(is/Pd.soRx hyperbase/Cp.s great/C extra/C today/C)",
                "(is/Pd.{[so][xr]} hyperbase/Cp.s *O *X *R)",
            )
            == []
        )

    def test_match_pattern_argroles_brackets_no_vars(self):
        """bracket matching without variables"""
        assert match_pattern(
            "(is/Pd.sox hyperbase/Cp.s great/C today/C)",
            "(is/Pd.{[so]x} hyperbase/Cp.s * *)",
        ) == [{}]

    # [] ordered subsequence brackets -- outside {} (bare)

    def test_match_pattern_argroles_bare_brackets1(self):
        """[so] outside {}: matches exact argroles"""
        assert match_pattern(
            "(is/Pd.so hyperbase/Cp.s great/C)", "(is/Pd.[so] hyperbase/Cp.s *X)"
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_bare_brackets2(self):
        """[so] outside {}: matches with extras before"""
        assert match_pattern(
            "(is/Pd.xso today/C hyperbase/Cp.s great/C)",
            "(is/Pd.[so] hyperbase/Cp.s *X)",
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_bare_brackets3(self):
        """[so] outside {}: matches with extras after"""
        assert match_pattern(
            "(is/Pd.sox hyperbase/Cp.s great/C today/C)",
            "(is/Pd.[so] hyperbase/Cp.s *X)",
        ) == [{"X": hedge("great/C")}]

    def test_match_pattern_argroles_bare_brackets4(self):
        """[so] outside {}: fails when reversed"""
        assert (
            match_pattern(
                "(is/Pd.os great/C hyperbase/Cp.s)",
                "(is/Pd.[so] hyperbase/Cp.s *X)",
            )
            == []
        )

    def test_match_pattern_argroles_bare_brackets5(self):
        """[so] outside {}: fails when not contiguous"""
        assert (
            match_pattern(
                "(is/Pd.sxo hyperbase/Cp.s today/C great/C)",
                "(is/Pd.[so] hyperbase/Cp.s *X)",
            )
            == []
        )

    def test_match_pattern_match_connectors1(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C)", "(PRED/P hyperbase/Cp.s X ...)"
        ) == [{"PRED": hedge("is/P"), "X": hedge("great/C")}]

    def test_match_pattern_match_connectors2(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C)", "(X/P hyperbase/Cp.s X ...)"
        ) == [{"X": hedge("(list/J/. is/P great/C)")}]

    def test_match_pattern_argroles_match_connectors1(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(PRED/Pd.sc hyperbase/Cp.s X ...)"
        ) == [{"PRED": hedge("is/Pd.sc"), "X": hedge("great/C")}]

    def test_match_pattern_argroles_match_connectors2(self):
        assert match_pattern(
            "(is/Pd.sc hyperbase/Cp.s great/C)", "(X/Pd.sc hyperbase/Cp.s X ...)"
        ) == [{"X": hedge("(list/J/. is/Pd.sc great/C)")}]

    def test_match_pattern_predicate_singleton(self):
        assert match_pattern("keep/Pd..-i-----/en", "keep/Pd..-i-----") == [{}]

    def test_match_pattern_debug_case_1(self):
        assert match_pattern(
            "(said/Pd.sr.<f-----/en entner/Cp.s/en (did/P.so.<f-----/en (of/Br.ma/en all/Cd/en ("
            "the/Md/en people/Cc.p/en)) (the/Md/en (right/Ma/en thing/Cc.s/en))))",
            "(said/Pd.{sr}.<f----- */C *)",
        ) == [{}]

    def test_match_pattern_debug_case_2(self):
        assert match_pattern(
            "(said/Pd.sxr.<f-----/en (+/B.ma/. providers/Cc.p/en service/Cc.s/en) (on/Tt/en (+/B.ma/. ("
            "with/Br.ma/en (a/Md/en call/Cc.s/en) (+/B.ma/. (+/B.ma/. pai/Cp.s/en ajit/Cp.s/en) "
            "chairman/Cp.s/en)) (last/Ma/en week/Cc.s/en))) (by/T/en ((up/M/en was/P.s.<f-----/en) ("
            "cellular/Ma/en usage/Cc.s/en))))",
            "(said/Pd.{sr}.<f----- */C *)",
        ) == [{}]

    def test_match_pattern_complex(self):
        s = (
            "(says/Pd.rr.|f--3s-/en (calls/Pr.so.|f--3s-/en */C (*/M (draconian/Ma/en (+/B.am/. coronavirus/Cc.s/en "
            "restrictions/Cc.p/en)))) */R)"
        )
        pattern = hedge(s)
        s = (
            "(says/Pd.rr.|f--3s-/en ((+/B.aaa/. ali/Cp.s/en wentworth/Cp.s/en"
            " tests/Cp.p/en) (+/B.aaa/. ali/Cp.s/en wentworth/Cp.s/en "
            "tests/Cp.p/en) (for/T/en coronavirus/Cp.s/en)) "
            "('s/Pr.s.|f--3s-/en (+/B.aaa/. ali/Cp.s/en wentworth/Cp.s/en "
            "tests/Cp.p/en)))"
        )
        edge = hedge(s)
        assert match_pattern(edge, pattern) == []

    def test_match_pattern_fun_var1(self):
        s = "((var */P PRED) */C */C)"
        pattern = hedge(s)
        s = "(says/Pd x/C y/C)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{"PRED": hedge("says/Pd")}]

    def test_match_pattern_fun_var2(self):
        s = "((var (*/M VERB/P) PRED) */C */C)"
        pattern = hedge(s)
        s = "((will/M say/Pd) x/C y/C)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [
            {"PRED": hedge("(will/M say/Pd)"), "VERB": hedge("say/Pd")}
        ]

    def test_match_pattern_fun_var3(self):
        s = "((var (*/M VERB/P) PRED) */C */C)"
        pattern = hedge(s)
        s = "((var (will/M say/Pd) PRED) x/C y/C)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [
            {"PRED": hedge("(will/M say/Pd)"), "VERB": hedge("say/Pd")}
        ]

    ##########################
    def test_match_pattern_repeated_var_funs1(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/P hyperbase/Cp.s (var */C PROP) (var */C EXTRA) (var */C EXTRA))",
        ) == [
            {
                "PROP": hedge("great/C"),
                "EXTRA": hedge("(list/J/. today/C (after/J x/C))"),
            }
        ]

    def test_match_pattern_repeated_var_funs2(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C today/C)",
            "(is/P hyperbase/Cp.s (var * PROP) (var * EXTRA) (var * EXTRA))",
        ) == [{"PROP": hedge("great/C"), "EXTRA": hedge("(list/J/. today/C today/C)")}]

    def test_match_pattern_repeated_var_funs3(self):
        assert match_pattern(
            "(is/Pd.scxx hyperbase/Cp.s great/C today/C (after/J x/C))",
            "(is/Pd.{scxx} hyperbase/Cp.s (var * PROP) (var * EXTRA) (var * EXTRA))",
        ) == [
            {
                "EXTRA": hedge("(list/J/. today/C (after/J x/C))"),
                "PROP": hedge("great/C"),
            },
            {
                "EXTRA": hedge("(list/J/. (after/J x/C) today/C)"),
                "PROP": hedge("great/C"),
            },
        ]

    def test_match_pattern_repeated_var_funs4(self):
        assert match_pattern(
            "(is/Pd.scxx hyperbase/Cp.s great/C today/C today/C)",
            "(is/Pd.{scxx} hyperbase/Cp.s (var * PROP) (var * EXTRA) (var * EXTRA))",
        ) == [{"PROP": hedge("great/C"), "EXTRA": hedge("(list/J/. today/C today/C)")}]

    def test_match_pattern_repeated_var_funs5(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C)",
            "(is/P hyperbase/Cp.s (var * PROP) (var * EXTRA))",
            curvars={"PROP": hedge("great/C")},
        ) == [{"PROP": hedge("(list/J/. great/C great/C)"), "EXTRA": hedge("today/C")}]

    def test_match_pattern_repeated_var_funs6(self):
        assert match_pattern(
            "(is/P hyperbase/Cp.s great/C today/C)",
            "(is/P hyperbase/Cp.s (var * PROP) (var * EXTRA))",
            curvars={"PROP": hedge("abc/C")},
        ) == [{"PROP": hedge("(list/J/. abc/C great/C)"), "EXTRA": hedge("today/C")}]

    def test_match_pattern_repeated_var_funs7(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C)",
            "(is/Pd.{scx} hyperbase/Cp.s (var */C PROP) (var */C EXTRA))",
            curvars={"PROP": hedge("great/C")},
        ) == [{"PROP": hedge("(list/J/. great/C great/C)"), "EXTRA": hedge("today/C")}]

    def test_match_pattern_repeated_var_funs8(self):
        assert match_pattern(
            "(is/Pd.scx hyperbase/Cp.s great/C today/C)",
            "(is/P.{sc} hyperbase/Cp.s (var * PROP) (var * EXTRA))",
            curvars={"PROP": hedge("abc/C")},
        ) == [{"EXTRA": hedge("today/C"), "PROP": hedge("(list/J/. abc/C great/C)")}]

    ##########################

    def test_match_pattern_fun_atoms1(self):
        s = "(atoms */P)"
        pattern = hedge(s)
        s = "says/Pd.rr.|f--3s-/en"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_atoms2(self):
        s = "(atoms says/P)"
        pattern = hedge(s)
        s = "says/Pd.rr.|f--3s-/en"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_atoms3(self):
        s = "(atoms say/P)"
        pattern = hedge(s)
        s = "says/Pd.rr.|f--3s-/en"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == []

    def test_match_pattern_fun_atoms4(self):
        s = "(atoms VERB/P)"
        pattern = hedge(s)
        s = "says/Pd.rr.|f--3s-/en"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [
            {"VERB": hedge("says/Pd.rr.|f--3s-/en")}
        ]

    def test_match_pattern_fun_atoms5(self):
        s = "(atoms VERB/P)"
        pattern = hedge(s)
        s = "(will/M say/Pd)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{"VERB": hedge("say/Pd")}]

    def test_match_pattern_fun_atoms6(self):
        s = "(atoms */M VERB/P)"
        pattern = hedge(s)
        s = "(will/M say/Pd)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{"VERB": hedge("say/Pd")}]

    def test_match_pattern_fun_atoms7(self):
        s = "(atoms not/M VERB/P)"
        pattern = hedge(s)
        s = "(will/M say/Pd)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == []

    def test_match_pattern_fun_atoms8(self):
        s = "(atoms will/M VERB/P)"
        pattern = hedge(s)
        s = "(will/M (not/M say/Pd))"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{"VERB": hedge("say/Pd")}]

    def test_match_pattern_fun_atoms9(self):
        s = "(atoms MOD/M VERB/P)"
        pattern = hedge(s)
        s = "(will/M (not/M say/Pd))"
        edge = hedge(s)
        result = match_pattern(edge, pattern)
        assert {"MOD": hedge("not/M"), "VERB": hedge("say/Pd")} in result
        assert {"MOD": hedge("will/M"), "VERB": hedge("say/Pd")} in result
        assert len(result) == 2

    def test_match_pattern_fun_atoms10(self):
        s = "((atoms MOD/M VERB/P.so) * *)"
        pattern = hedge(s)
        s = "((will/M (not/M say/Pd.so)) x/C y/C)"
        edge = hedge(s)
        result = match_pattern(edge, pattern)
        assert {"MOD": hedge("not/M"), "VERB": hedge("say/Pd.so")} in result
        assert {"MOD": hedge("will/M"), "VERB": hedge("say/Pd.so")} in result
        assert len(result) == 2

    def test_match_pattern_fun_atoms11(self):
        s = "((atoms MOD/M VERB/P.so) X Y)"
        pattern = hedge(s)
        s = "((will/M (not/M say/Pd.so)) x/C y/C)"
        edge = hedge(s)
        result = match_pattern(edge, pattern)
        assert {
            "MOD": hedge("not/M"),
            "VERB": hedge("say/Pd.so"),
            "X": hedge("x/C"),
            "Y": hedge("y/C"),
        } in result
        assert {
            "MOD": hedge("will/M"),
            "VERB": hedge("say/Pd.so"),
            "X": hedge("x/C"),
            "Y": hedge("y/C"),
        } in result
        assert len(result) == 2

    def test_match_pattern_fun_any1(self):
        s = "((any says/P.sr writes/P.sr) * *)"
        pattern = hedge(s)
        s = "(says/P.sr mary/Cp.s (are/P.sc you/Ci nice/Ca))"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_any2(self):
        s = "((any says/P.{sr} writes/P.{sr}) * *)"
        pattern = hedge(s)
        s = "(writes/P.sr mary/Cp.s (are/P.sc you/Ci nice/Ca))"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_any3(self):
        s = "((any says/P.{sr} writes/P.{sr}) * *)"
        pattern = hedge(s)
        s = "(shouts/P.sr mary/Cp.s (are/P.sc you/Ci nice/Ca))"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == []

    def test_match_pattern_fun_any4(self):
        s = "(says/P.sr * (any (are/P.{sc} */Ci (var */Ca PROP)) (var */R X)))"
        pattern = hedge(s)
        s = "(says/P.sr mary/Cp.s (are/P.sc you/Ci nice/Ca))"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{"PROP": hedge("nice/Ca")}]

    def test_match_pattern_fun_any5(self):
        s = "(says/P.{sr} * (any (are/P.{sc} */Ci (var */Ca PROP)) (var */R X)))"
        pattern = hedge(s)
        s = "(says/P.sr mary/Cp.s (is/P.sc he/Ci nice/Ca))"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{"X": hedge("(is/P.sc he/Ci nice/Ca)")}]

    def test_match_pattern_fun_atoms_any1(self):
        s = "((atoms (any say/P.{s} speak/P.{s})) *)"
        pattern = hedge(s)
        s = "((does/M (not/M speak/P.s)) mary/Cp.s)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_atoms_any2(self):
        s = "((atoms (any say/P.{s} speak/P.{s}) does/M) *)"
        pattern = hedge(s)
        s = "((does/M (not/M speak/P.s)) mary/Cp.s)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_deep1(self):
        pattern = hedge("(deep red/M)")
        edge = hedge("red/M")
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_deep2(self):
        pattern = hedge("(deep red/M)")
        edge = hedge("(red/M piano/C)")
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_deep3(self):
        pattern = hedge("(deep red/M)")
        edge = hedge("(the/M (red/M piano/C))")
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_deep4(self):
        pattern = hedge("(deep red/M)")
        edge = hedge("(the/M (blue/M piano/C))")
        assert match_pattern(edge, pattern) == []

    def test_match_pattern_fun_deep5(self):
        pattern = hedge("(deep COLOR/M)")
        edge = hedge("(the/M (red/M piano/C))")
        result = match_pattern(edge, pattern)
        assert {"COLOR": hedge("the/M")} in result
        assert {"COLOR": hedge("red/M")} in result
        assert len(result) == 2

    def test_match_pattern_fun_deep6(self):
        pattern = hedge("(deep (any piano/C (grand/M piano/C)))")
        edge = hedge("(the/M (red/M (grand/M piano/C)))")
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_deep7(self):
        pattern = hedge("(deep red/M)")
        edge = hedge("(red/M (red/M (red/M piano/C)))")
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_argroles2(self):
        s = "((atoms has/M said/P.{so}) */C */C)"
        pattern = hedge(s)
        s = "((has/M said/Pd.so) x/C y/C)"
        edge = hedge(s)
        assert match_pattern(edge, pattern) == [{}]

    def test_match_pattern_fun_argroles8(self):
        s = """
        (says/Pd.{r}.|f--3s-/en (var (executes/P.{o}.|f--3s-/en (+/B.{mm}/. (15/M#/en people/Cc.p/en)
        (for/Br.{ma}/en 10/C#/en (+/B.{ma}/. convictions/Cc.p/en terrorism/Cc.s/en)))) CLAIM))
        """
        pattern = hedge(s)
        s = """
        (says/Pd.r.|f--3s-/en (var (executes/P.o.|f--3s-/en (+/B.mm/. (15/M#/en people/Cc.p/en) (for/Br.ma/en 10/C#/en
        (+/B.am/. terrorism/Cc.s/en convictions/Cc.p/en)))) CLAIM))
        """
        edge = hedge(s)
        matches = match_pattern(edge, pattern)
        assert matches != []
        # self.assertEqual(matches[0]['ACTOR'], hedge('jordan/Cp.s/en'))

    def test_match_pattern_fun_argroles9(self):
        s = """
        (says/Pd.{sr}.|f--3s-/en (var jordan/Cp.s/en ACTOR) (var (executes/P.{o}.|f--3s-/en (+/B.{mm}/.
        (15/M#/en people/Cc.p/en) (for/Br.{ma}/en 10/C#/en (+/B.{ma}/. convictions/Cc.p/en terrorism/Cc.s/en)))) CLAIM))
        """
        pattern = hedge(s)
        s = """
        (says/Pd.sr.|f--3s-/en (var jordan/Cp.s/en ACTOR) (var (executes/P.o.|f--3s-/en (+/B.mm/.
        (15/M#/en people/Cc.p/en) (for/Br.ma/en 10/C#/en (+/B.am/. terrorism/Cc.s/en convictions/Cc.p/en)))) CLAIM))
        """
        edge = hedge(s)
        matches = match_pattern(edge, pattern)
        assert matches != []
        assert matches[0]["ACTOR"] == hedge("jordan/Cp.s/en")

    def test_match_pattern_real_case1(self):
        s = """((atoms heavily/M/en also/M/en influenced/Pd.{pa}.<pf----/en was/Mv.<f-----/en)
                    (var * ORIG) (* (var * TARG)))"""
        pattern = hedge(s)
        s = """((was/Mv.<f-----/en (also/M/en (heavily/M/en influenced/Pd.{pa}.<pf----/en)))
                    he/Ci/en (by/T/en macy/Cp.s/en))"""
        edge = hedge(s)
        matches = match_pattern(edge, pattern)
        assert matches == [{"ORIG": hedge("he/Ci/en"), "TARG": hedge("macy/Cp.s/en")}]

    def test_match_pattern_real_ca2(self):
        s = """(*/J (*/J (var */R CAUSE) *) (var * EFFECT))"""
        pattern = hedge(s)
        s = """(and/J/en (var ((to/Mi/en (have/Mv.-i-----/en been/P.c.<pf----/en)) (extremely/M/en busy/Ca/en)) CAUSE)
                   (var (could/Mm/en (not/Mn/en (be/Mv.-i-----/en blamed/Pd..<pf----/en))) EFFECT))"""
        edge = hedge(s)
        matches = match_pattern(edge, pattern)
        assert matches == []

    def test_more_general1(self):
        edge1 = hedge("*")
        edge2 = hedge("moon/C")
        assert more_general(edge1, edge2)

    def test_more_general2(self):
        edge1 = hedge("*")
        edge2 = hedge("((going/M is/P.sx) mary/C (to/T (the/M moon/C)))")
        assert more_general(edge1, edge2)

    def test_more_general3(self):
        edge1 = hedge("((going/M is/P.sx) */C (to/T (the/M moon/C)))")
        edge2 = hedge("((going/M is/P.sx) mary/C (to/T (the/M moon/C)))")
        assert more_general(edge1, edge2)

    def test_more_general4(self):
        edge1 = hedge("((going/M is/P.sx) */C (to/T */C))")
        edge2 = hedge("((going/M is/P.sx) */C (to/T (the/M moon/C)))")
        assert more_general(edge1, edge2)

    def test_is_variable1(self):
        edge = hedge("((going/M is/P.sx) */C (to/T */C))")
        assert not edge.is_variable()

    def test_is_variable2(self):
        edge = hedge("(var ((going/M is/P.sx) */C (to/T */C)) X)")
        assert edge.is_variable()

    def test_contains_variable1(self):
        edge = hedge("((going/M is/P.sx) */C (to/T */C))")
        assert not edge.contains_variable()

    def test_contains_variable2(self):
        edge = hedge("(var ((going/M is/P.sx) */C (to/T */C)) X)")
        assert edge.contains_variable()

    def test_contains_variable3(self):
        edge = hedge("((going/M is/P.sx) (var */C XYZ) (to/T */C))")
        assert edge.contains_variable()

    def test_contains_variable4(self):
        edge = hedge("apples/C")
        assert not edge.contains_variable()

    def test_common_pattern1(self):
        edge1 = hedge("(likes/P.so mary/C chess/C)")
        edge2 = hedge("(likes/P.so john/C mary/C)")
        assert str(common_pattern(edge1, edge2)) == "(likes/P.{so} */C */C)"

    def test_common_pattern2(self):
        edge1 = hedge("(likes/P.so mary/C chess/C)")
        edge2 = hedge("(likes/P.sox john/C mary/C x/C)")
        assert str(common_pattern(edge1, edge2)) == "(likes/P.{so} */C */C)"

    def test_common_pattern3(self):
        edge1 = hedge("(likes/P mary/C chess/C)")
        edge2 = hedge("(likes/P john/C mary/C)")
        assert str(common_pattern(edge1, edge2)) == "(likes/P */C */C)"

    def test_common_pattern4(self):
        edge1 = hedge("(likes/P.so mary/C chess/C)")
        edge2 = hedge("(loves/P.so john/C mary/C)")
        assert str(common_pattern(edge1, edge2)) == "(*/P.{so} */C */C)"

    def test_common_pattern5(self):
        edge1 = hedge("(likes/P.so mary/C chess/C)")
        edge2 = hedge("(loves/P.so mary/C mary/C)")
        assert str(common_pattern(edge1, edge2)) == "(*/P.{so} mary/C */C)"

    def test_common_pattern6(self):
        edge1 = hedge("(loves/P.so mary/C chess/C)")
        edge2 = hedge("(loves/P.so mary/C mary/C)")
        assert str(common_pattern(edge1, edge2)) == "(loves/P.{so} mary/C */C)"

    def test_common_pattern7(self):
        edge1 = hedge("mary/C")
        edge2 = hedge("john/C")
        assert str(common_pattern(edge1, edge2)) == "*/C"

    def test_common_pattern8(self):
        edge1 = hedge("mary/C")
        edge2 = hedge("red/M")
        assert str(common_pattern(edge1, edge2)) == "*"

    def test_common_pattern9(self):
        edge1 = hedge("mary/C")
        edge2 = hedge("(loves/P.so mary/C mary/C)")
        assert str(common_pattern(edge1, edge2)) == "*"

    def test_common_pattern10(self):
        edge1 = hedge("(likes/P mary/C chess/C)")
        edge2 = hedge("(likes/P john/C mary/C x/C)")
        assert str(common_pattern(edge1, edge2)) == "*/R"

    def test_common_pattern11(self):
        edge1 = hedge("(likes/P.so mary/C (of/B.ma games/C chess/C))")
        edge2 = hedge("(likes/P.sox john/C (of/B.ma games/C go/C) x/C)")
        assert (
            str(common_pattern(edge1, edge2))
            == "(likes/P.{so} */C (of/B.{ma} games/C */C))"
        )

    def test_common_pattern12(self):
        edge1 = hedge("(likes/P.so/en mary/C/en (of/B.ma/en games/C/en chess/C/en))")
        edge2 = hedge(
            "(likes/P.sox/en joe/C/en (of/B.ma/en games/C/en go/C/en) x/C/en)"
        )
        assert (
            str(common_pattern(edge1, edge2))
            == "(likes/P.{so} */C (of/B.{ma} games/C */C))"
        )

    def test_common_pattern13(self):
        edge1 = hedge(
            """
            (said/Pd.rs.<f-----/en
                (is/P.sc.|f--3s-/en
                    (the/Md/en (only/Ma/en difference/Cc.s/en))
                    (for/Br.ma/en
                        (of/Br.ma/en (the/Md/en amount/Cc.s/en) pixels/Cc.p/en)
                        (of/Br.ma/en (a/Md/en lot/Cc.s/en) content/Cc.s/en)))
                neikirk/Cp.s/en)
            """
        )
        edge2 = hedge(
            """
            (said/Pd.xsorr.<f-----/en (spent/Pd.xxx.<pf----/en ((and/Mj/en
            with/T/en) (vast/Ma/en (+/B.mm/. numbers/Cc.p/en (of/Jr.ma/en
            people/Cc.p/en (and/J/en ((now/M/en working/P.x.|pg----/en)
            (from/T/en home/Cc.s/en)) (using/Pd.or.|pg----/en (and/J/en
            (+/B.am/. video/Cc.s/en chat/Cc.s/en) (digital/Ma/en
            messages/Cc.p/en)) ((to/Mi/en stay/P.x.-i-----/en) (in/T/en
            (with/Br.ma/en touch/Cc.s/en (and/J/en friends/Cc.p/en
            family/Cc.s/en)))))))))) (as/T/en (increase/Pd.so.|f-----/en
            users/Cc.p/en (their/Mp/en time/Cc.s/en))) (on/T/en (+/B.am/.
            streaming/Cc.s/en platforms/Cc.p/en))) breton/Cp.s/en
            streamers/Cc.p/en (had/P.o?.<f-----/en (a/Md/en role/Cc.s/en)
            ((to/Mi/en play/P.x.-i-----/en) (in/T/en (ensuring/P.o.|pg----/en
            (+/B.am/. telecom/Cc.s/en operators/Cc.p/en))))) ((n't/Mn/en
            were/P.c.<f-----/en) overwhelmed/Ca/en))
            """
        )
        assert (
            str(common_pattern(edge1, edge2))
            == "(said/Pd.{sr}.<f----- */Cp.s (*/P.{c} */C))"
        )

    def test_common_pattern14(self):
        edge1 = hedge(
            """
            (said/Pd.rsx.<f-----/en (think/P.sr.|f-----/en i/Ci/en (that/T/en
            (is/P.sc.|f--3s-/en (the/Md/en impact/Cc.s/en) (somewhat/M/en
            marginal/Ca/en)))) he/Ci/en (noting/Pd.r.|pg----/en (that/T/en
            (makes/P.sr.|f--3s-/en (of/Br.ma/en ('s/Bp.am/en youtube/Cm/en
            lack/Cc.s/en) (+/B.am/. 4/C#/en (+/B.am/. k/Cp.s/en
            content/Cc.s/en))) (+/J.mm/. (in/Jr.ma/en (of/Jr.ma/en
            (less/P.s.-------/en it/Ci/en) (a/Md/en factor/Cc.s/en))
            (of/Br.ma/en (the/Md/en (((most/M^/en bandwidth/Ma/en) heavy/Ma/en)
            sort/Cc.s/en)) video/Cc.s/en)) (than/Jr.ma/en (paid/Mv.<pf----/en
            services/Cc.p/en) (producing/P.o.|pg----/en (their/Mp/en (own/Ma/en
            (4/M#/en (+/B.am/. k/Cc.s/en fare/Cc.s/en)))))))))))
            """
        )
        edge2 = hedge(
            """
            (said/Pd.sr.<f-----/en he/Ci/en ((again/M/en (would/Mm/en
            speak/P.sx.-i-----/en)) he/Ci/en (with/T/en hastings/Cp.s/en)))
            """
        )
        assert (
            str(common_pattern(edge1, edge2))
            == "(said/Pd.{sr}.<f----- he/Ci (*/P.{s} */Ci))"
        )

    def test_common_pattern_var1(self):
        edge1 = hedge(
            """(said/Pd.rsx.<f-----/en (think/P.sr.|f-----/en (var i/Ci/en SUBJ)
            (that/T/en (is/P.sc.|f--3s-/en (the/Md/en impact/Cc.s/en)
            (somewhat/M/en marginal/Ca/en)))) he/Ci/en (noting/Pd.r.|pg----/en
            (that/T/en (makes/P.sr.|f--3s-/en (of/Br.ma/en ('s/Bp.am/en
            youtube/Cm/en lack/Cc.s/en) (+/B.am/. 4/C#/en (+/B.am/. k/Cp.s/en
            content/Cc.s/en))) (+/J.mm/. (in/Jr.ma/en (of/Jr.ma/en
            (less/P.s.-------/en it/Ci/en) (a/Md/en factor/Cc.s/en))
            (of/Br.ma/en (the/Md/en (((most/M^/en bandwidth/Ma/en) heavy/Ma/en)
            sort/Cc.s/en)) video/Cc.s/en)) (than/Jr.ma/en (paid/Mv.<pf----/en
            services/Cc.p/en) (producing/P.o.|pg----/en (their/Mp/en (own/Ma/en
            (4/M#/en (+/B.am/. k/Cc.s/en fare/Cc.s/en)))))))))))
            """
        )
        edge2 = hedge("""(said/Pd.sr.<f-----/en he/Ci/en ((again/M/en (would/Mm/en
                      speak/P.sx.-i-----/en)) (var he/Ci/en SUBJ) (with/T/en hastings/Cp.s/en)))""")
        assert (
            str(common_pattern(edge1, edge2))
            == "(said/Pd.{sr}.<f----- he/Ci (*/P.{s} (var */Ci SUBJ)))"
        )

    def test_common_pattern_var2(self):
        edge1 = hedge(
            "(likes/P.so (var mary/C PERSON) (of/B.ma games/C (var chess/C GAME)))"
        )
        edge2 = hedge("(likes/P.sox john/C zzz/C x/C)")
        assert common_pattern(edge1, edge2) is None

    def test_common_pattern_var3(self):
        edge1 = hedge(
            "(likes/P.{sox} (var mary/C PERSON) (of/B.ma games/C (var chess/C GAME)) (var sometimes/C WHEN))"
        )
        edge2 = hedge("(likes/P.so john/C (of/B.ma games/C go/C))")
        assert common_pattern(edge1, edge2) is None

    def test_common_pattern_repeated_vars_1(self):
        edge1 = hedge("((var is/P.sc X) (var (my/M name/C) X) (var telmo/C Z))")
        edge2 = hedge("((var is/P.sc X) (var (her/M name/C) X) (var maria/C Z))")
        assert common_pattern(edge1, edge2) == hedge(
            "((var is/P.{sc} X) (var (*/M name/C) X) (var */C Z))"
        )

    def test_common_pattern_repeated_vars_2(self):
        edge1 = hedge("((var is/P.sc X) (var (my/M name/C) Y) (var telmo/C Z))")
        edge2 = hedge("((var is/P.sc X) (var (her/M name/C) X) (var maria/C Z))")
        assert common_pattern(edge1, edge2) is None

    def test_common_pattern_repeated_vars_3(self):
        edge1 = hedge(
            "((var is/P.scx X) (var (my/M name/C) X) (var telmo/C Z) (in/T 2023/C))"
        )
        edge2 = hedge("((var is/P.sc X) (var (her/M name/C) X) (var maria/C Z))")
        assert common_pattern(edge1, edge2) == hedge(
            "((var is/P.{sc} X) (var (*/M name/C) X) (var */C Z))"
        )

    def test_common_pattern_repeated_vars_4(self):
        edge1 = hedge("((var is/P.sc X) (my/M name/C) (var telmo/C Z))")
        edge2 = hedge("((var is/P.sc X) (var (her/M name/C) X) (var maria/C Z))")
        assert common_pattern(edge1, edge2) is None

    def test_common_pattern_repeated_vars_5(self):
        edge1 = hedge("((var is/J X) (my/M name/C) (var telmo/C Z))")
        edge2 = hedge("((var is/J X) (var (her/M name/C) X) (var maria/C Z))")
        assert common_pattern(edge1, edge2) is None

    def test_common_pattern_repeated_vars_6(self):
        edge1 = hedge("((var is/P.c X) (var telmo/C Z))")
        edge2 = hedge("((var is/P.sc X) (var (her/M name/C) X) (var maria/C Z))")
        assert common_pattern(edge1, edge2) is None

    def test_common_pattern_misc1(self):
        edge1 = hedge("(*/P.{sx} (var */C EFFECT) (*/T (var * CAUSE)))")
        edge2 = hedge("(*/P.{sxx} (var */C EFFECT) * (*/T (var * CAUSE)))")
        assert common_pattern(edge1, edge2) == edge1

    def test_merge_edges1(self):
        edge1 = hedge("(likes/P.{sox} */C (of/B.ma games/C */C) sometimes/C)")
        edge2 = hedge("(loves/P.{sox} */C */C sometimes/C)")
        assert merge_patterns(edge1, edge2) == hedge(
            "((any likes/P.{sox} loves/P.{sox}) */C (any (of/B.ma games/C */C) */C) sometimes/C)"
        )

    def test_merge_edges2(self):
        edge1 = hedge("(likes/P.{sox} */C (of/B.ma games/C */C) sometimes/C)")
        edge2 = hedge("(loves/P.{so} */C */C)")
        assert merge_patterns(edge1, edge2) is None

    def test_merge_edges3(self):
        edge1 = hedge("(likes/P.{so} */C (of/B.ma games/C */R))")
        edge2 = hedge("(loves/P.{so} */C (of/B.ma games/C */C))")
        assert merge_patterns(edge1, edge2) == hedge(
            "((any likes/P.{so} loves/P.{so}) */C (of/B.ma games/C (any */R */C)))"
        )

    def test_merge_edges4(self):
        edge1 = hedge("(likes/P.{so} */C (of/B.ma games/C */R))")
        edge2 = hedge("(likes/P.{so} */C (of/B.ma games/C */R))")
        assert merge_patterns(edge1, edge2) == hedge(
            "(likes/P.{so} */C (of/B.ma games/C */R))"
        )

    def test_merge_edges5(self):
        edge1 = hedge("((any likes/P.{so} prefers/P.{so}) */C */C)")
        edge2 = hedge("(loves/P.{so} */C */C)")
        assert merge_patterns(edge1, edge2) == hedge(
            "((any likes/P.{so} prefers/P.{so} loves/P.{so}) */C */C)"
        )

    # class: membership supplied by the caller

    @staticmethod
    def _professions(name: str, edge: object) -> bool:
        return name == "professions" and str(edge) in {"doctor/Cc", "nurse/Cc"}

    def test_fun_class_member(self) -> None:
        assert match_pattern(
            "doctor/Cc", "(class */C professions)", classes=self._professions
        ) == [{}]

    def test_fun_class_non_member(self) -> None:
        assert (
            match_pattern(
                "paris/Cp", "(class */C professions)", classes=self._professions
            )
            == []
        )

    def test_fun_class_inner_pattern_must_match(self) -> None:
        # A member that fails the inner pattern's type does not match.
        assert (
            match_pattern(
                "doctor/Cc", "(class */P professions)", classes=self._professions
            )
            == []
        )

    def test_fun_class_other_class(self) -> None:
        assert (
            match_pattern(
                "doctor/Cc", "(class */C countries)", classes=self._professions
            )
            == []
        )

    def test_fun_class_without_test_matches_nothing(self) -> None:
        assert match_pattern("doctor/Cc", "(class */C professions)") == []

    def test_fun_class_in_argument_with_var(self) -> None:
        pattern = "(is/P.sc (var (class */C professions) WHO) *)"
        assert match_pattern(
            "(is/P.sc doctor/Cc tired/Ca)", pattern, classes=self._professions
        ) == [{"WHO": hedge("doctor/Cc")}]
        assert (
            match_pattern(
                "(is/P.sc paris/Cp big/Ca)", pattern, classes=self._professions
            )
            == []
        )

    def test_fun_class_type_looks_through(self) -> None:
        edge = hedge("(class */C professions)")
        assert edge is not None
        assert edge.is_fun_pattern()
        assert edge.mtype() == "C"

    # logical patterns: and, or, not

    SAYS = "(says/P.sr mary/Cp.s (are/P.sc you/Ci nice/Ca))"

    def test_fun_or_first_alternative(self) -> None:
        pattern = "((or says/P.sr writes/P.sr) * *)"
        assert match_pattern(self.SAYS, pattern) == [{}]

    def test_fun_or_no_alternative(self) -> None:
        pattern = "((or shouts/P.{sr} writes/P.{sr}) * *)"
        assert match_pattern(self.SAYS, pattern) == []

    def test_fun_or_binds_the_matching_alternative(self) -> None:
        pattern = "(says/P.sr * (or (is/P.{sc} */Ci (var */Ca A)) (var */R X)))"
        assert match_pattern(self.SAYS, pattern) == [
            {"X": hedge("(are/P.sc you/Ci nice/Ca)")}
        ]

    def test_fun_and_all_match(self) -> None:
        pattern = "(and (says/P.{sr} * *) (atoms mary/Cp))"
        assert match_pattern(self.SAYS, pattern) == [{}]

    def test_fun_and_one_fails(self) -> None:
        pattern = "(and (says/P.{sr} * *) (atoms john/Cp))"
        assert match_pattern(self.SAYS, pattern) == []

    def test_fun_and_single_member(self) -> None:
        assert match_pattern(self.SAYS, "(and (says/P.{sr} * *))") == [{}]
        assert match_pattern(self.SAYS, "(and (writes/P.{sr} * *))") == []

    def test_fun_and_merges_variables(self) -> None:
        pattern = "(and (says/P.sr WHO/C *) (says/P.sr * WHAT/R))"
        assert match_pattern(self.SAYS, pattern) == [
            {
                "WHO": hedge("mary/Cp.s"),
                "WHAT": hedge("(are/P.sc you/Ci nice/Ca)"),
            }
        ]

    def test_fun_and_keeps_curvars(self) -> None:
        pattern = "(and (says/P.sr WHO/C *) (atoms mary/Cp))"
        result = match_pattern(self.SAYS, pattern, curvars={"Z": hedge("z/C")})
        assert result == [{"Z": hedge("z/C"), "WHO": hedge("mary/Cp.s")}]

    def test_fun_and_as_argument(self) -> None:
        pattern = "(says/P.sr (and */C (atoms mary/Cp)) *)"
        assert match_pattern(self.SAYS, pattern) == [{}]
        pattern = "(says/P.sr (and */C (atoms john/Cp)) *)"
        assert match_pattern(self.SAYS, pattern) == []

    def test_fun_and_without_arguments(self) -> None:
        # Built from a list: the string "(and)" parses as an atom.
        with pytest.raises(RuntimeError):
            match_pattern(self.SAYS, ["and"])

    def test_fun_not_inner_matches(self) -> None:
        assert match_pattern(self.SAYS, "(not (says/P.{sr} * *))") == []

    def test_fun_not_inner_fails(self) -> None:
        assert match_pattern(self.SAYS, "(not (writes/P.{sr} * *))") == [{}]

    def test_fun_not_binds_nothing(self) -> None:
        # The inner pattern fails, so its variable was never bound; what was
        # already bound is kept.
        pattern = "(not (writes/P.sr WHO/C *))"
        assert match_pattern(self.SAYS, pattern) == [{}]
        z = {"Z": hedge("z/C")}
        assert match_pattern(self.SAYS, pattern, curvars=z) == [z]

    def test_fun_not_one_argument(self) -> None:
        with pytest.raises(RuntimeError):
            match_pattern(self.SAYS, "(not says/P writes/P)")
        with pytest.raises(RuntimeError):
            match_pattern(self.SAYS, ["not"])

    def test_fun_not_as_argument(self) -> None:
        assert match_pattern(self.SAYS, "(says/P.sr (not john/Cp) *)") == [{}]
        assert match_pattern(self.SAYS, "(says/P.sr (not mary/Cp) *)") == []

    def test_fun_not_as_connector(self) -> None:
        assert match_pattern(self.SAYS, "((not writes/P.{sr}) * *)") == [{}]
        assert match_pattern(self.SAYS, "((not says/P.{sr}) * *)") == []

    def test_fun_not_deep(self) -> None:
        assert match_pattern(self.SAYS, "(not (deep nasty/Ca))") == [{}]
        assert match_pattern(self.SAYS, "(not (deep nice/Ca))") == []

    def test_fun_logical_nested(self) -> None:
        pattern = (
            "(and (says/P.sr WHO/C *)"
            " (or (atoms john/Cp) (atoms mary/Cp))"
            " (not (or (deep nasty/Ca) (deep rude/Ca))))"
        )
        assert match_pattern(self.SAYS, pattern) == [{"WHO": hedge("mary/Cp.s")}]
        pattern = "(and (says/P.sr WHO/C *) (not (not (deep nasty/Ca))))"
        assert match_pattern(self.SAYS, pattern) == []

    def test_fun_logical_needs_untyped_connector(self) -> None:
        # Parsed conjunctions and negations carry a type, and are ordinary
        # edges.
        for s in ("(and/J mary/C john/C)", "(or/J mary/C john/C)", "(not/M is/P)"):
            edge = hedge(s)
            assert edge is not None
            assert not edge.is_fun_pattern()
        assert match_pattern("(and/J mary/C john/C)", "(and/J * *)") == [{}]
        assert match_pattern("(not/M is/P)", "(not/M */P)") == [{}]

    # sequence patterns: next, near

    TEXT = (
        "(has/P.so (the/M city/C) (a/M problem/C))",
        "(is/P.sc (the/M weather/C) nice/Ca)",
        "(proposes/P.so (the/M mayor/C) (a/M plan/C))",
        "(is/P.sc (the/M plan/C) good/Ca)",
        "(likes/P.so mary/Cp (the/M plan/C))",
        "(has/P.so (the/M town/C) (a/M worry/C))",
    )

    def _text(self) -> list:
        return [hedge(s) for s in self.TEXT]

    def test_sequence_pattern_read(self) -> None:
        read = sequence_pattern(hedge("(next (*/P * *) (*/P * *) */R)"))
        assert read is not None
        assert (read.kind, len(read.members), read.span) == ("next", 3, 2)
        read = sequence_pattern(hedge("(near (*/P * *) */R)"))
        assert read is not None
        assert (read.kind, read.reach, read.span) == ("near", 3, 3)
        read = sequence_pattern(hedge("(near12 (*/P * *) */R)"))
        assert read is not None
        assert (read.kind, read.reach) == ("near", 12)
        assert sequence_pattern(hedge("(and (*/P * *) */R)")) is None
        assert sequence_pattern(hedge("(near/J a/C b/C)")) is None
        with pytest.raises(ValueError):
            sequence_pattern(hedge("(near (*/P * *))"))

    def test_sequence_is_fun_pattern(self) -> None:
        for s in ("(next * *)", "(near * *)", "(near5 * *)"):
            assert hedge(s).is_fun_pattern()
        for s in ("(near0 * *)", "(next2 * *)", "(near/J a/C b/C)", "(nearby * *)"):
            assert not hedge(s).is_fun_pattern()

    def test_sequence_single_edge_never_matches(self) -> None:
        assert match_pattern(self.TEXT[0], "(near (has/P.{so} * *) *)") == []
        assert match_pattern(self.TEXT[0], "(and (next * *) *)") == []

    def test_next_consecutive(self) -> None:
        found = match_sequence(
            self._text(), "(next (proposes/P.{so} WHO/C *) (is/P.{sc} * HOW/C))"
        )
        assert [m.at for m in found] == [(2, 3)]
        assert found[0].variables == {
            "WHO": hedge("(the/M mayor/C)"),
            "HOW": hedge("good/Ca"),
        }
        assert found[0].where == {"WHO": 2, "HOW": 3}

    def test_next_needs_the_edge_right_after(self) -> None:
        pattern = "(next (has/P.{so} * *) (proposes/P.{so} * *))"
        assert match_sequence(self._text(), pattern) == []

    def test_next_three_members(self) -> None:
        pattern = "(next (proposes/P.{so} * *) (is/P.{sc} * *) (likes/P.{so} WHO/C *))"
        found = match_sequence(self._text(), pattern)
        assert [m.at for m in found] == [(2, 3, 4)]
        assert found[0].variables == {"WHO": hedge("mary/Cp")}

    def test_near_default_reach(self) -> None:
        pattern = "(near (has/P.{so} * WHAT/C) (proposes/P.{so} WHO/C *))"
        found = match_sequence(self._text(), pattern)
        assert [m.at for m in found] == [(0, 2)]
        assert found[0].where == {"WHAT": 0, "WHO": 2}
        # Four edges away: past the default reach of three.
        pattern = "(near (has/P.{so} * *) (likes/P.{so} * *))"
        assert match_sequence(self._text(), pattern) == []

    def test_near_named_reach(self) -> None:
        pattern = "(near4 (has/P.{so} * *) (likes/P.{so} * *))"
        assert [m.at for m in match_sequence(self._text(), pattern)] == [(0, 4)]
        pattern = "(near1 (has/P.{so} * *) (proposes/P.{so} * *))"
        assert match_sequence(self._text(), pattern) == []

    def test_near_looks_forward_only(self) -> None:
        pattern = "(near (proposes/P.{so} * *) (has/P.{so} * *))"
        # The edge after is three away; the one before is never looked at.
        assert [m.at for m in match_sequence(self._text(), pattern)] == [(2, 5)]
        pattern = "(near2 (proposes/P.{so} * *) (has/P.{so} * *))"
        assert match_sequence(self._text(), pattern) == []

    def test_near_members_in_order_from_the_first(self) -> None:
        pattern = "(near (has/P.{so} * *) (is/P.{sc} * *) (is/P.{sc} * *))"
        # Each on a later edge than the one before, all within three of the
        # first.
        assert [m.at for m in match_sequence(self._text(), pattern)] == [(0, 1, 3)]
        pattern = "(near (has/P.{so} * *) (proposes/P.{so} * *) (is/P.{sc} * HOW/C))"
        found = match_sequence(self._text(), pattern)
        assert [m.at for m in found] == [(0, 2, 3)]
        assert found[0].variables == {"HOW": hedge("good/Ca")}
        pattern = "(near (has/P.{so} * *) (proposes/P.{so} * *) (likes/P.{so} * *))"
        assert match_sequence(self._text(), pattern) == []

    def test_near_earliest_edges(self) -> None:
        pattern = "(near5 (has/P.{so} * *) (is/P.{sc} WHAT/C *))"
        found = match_sequence(self._text(), pattern)
        assert [m.at for m in found] == [(0, 1)]
        assert found[0].variables == {"WHAT": hedge("(the/M weather/C)")}

    def test_sequence_stops_at_the_end(self) -> None:
        pattern = "(next (has/P.{so} * *) *)"
        assert [m.at for m in match_sequence(self._text(), pattern)] == [(0, 1)]
        assert match_sequence(self._text()[5:], pattern) == []
        assert match_sequence([], pattern) == []

    def test_sequence_first_binding_kept(self) -> None:
        pattern = "(near (has/P.{so} X/C *) (proposes/P.{so} X/C *))"
        found = match_sequence(self._text(), pattern)
        assert found[0].variables == {"X": hedge("(the/M city/C)")}
        assert found[0].where == {"X": 0}

    def test_sequence_place(self) -> None:
        read = sequence_pattern(hedge("(near2 * * *)"))
        assert read is not None
        hits = {(0, 3), (1, 4), (1, 5), (2, 5), (2, 6)}
        assert seq.place(read, 3, 10, lambda k, i: (k, i) in hits) == (3, 4, 5)
        assert seq.place(read, 3, 5, lambda k, i: (k, i) in hits) is None
        assert seq.place(read, 4, 10, lambda k, i: (k, i) in hits) is None

    def test_match_sequence_ordinary_pattern(self) -> None:
        found = match_sequence(self._text(), "(is/P.{sc} * HOW/C)")
        assert [m.at for m in found] == [(1,), (3,)]
        assert found[1].where == {"HOW": 3}


if __name__ == "__main__":
    unittest.main()
