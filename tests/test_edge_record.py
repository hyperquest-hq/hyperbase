"""Tests for EdgeRecord serialization."""

import pytest

from hyperbase.builders import hedge
from hyperbase.edge_record import EdgeRecord


def test_roundtrip_json():
    edge = hedge("(is/P.sc bob/C happy/C)")
    tok_pos = hedge("(0 1 2)")
    pr = EdgeRecord(
        edge=edge,
        text="bob is happy",
        tokens=["bob", "is", "happy"],
        tok_pos=tok_pos,
    )
    json_str = pr.to_json()
    pr2 = EdgeRecord.from_json(json_str)
    assert str(pr2.edge) == str(pr.edge)
    assert pr2.text == pr.text
    assert pr2.tokens == pr.tokens


def test_from_dict_invalid_edge_type():
    with pytest.raises(TypeError, match="str or Hyperedge"):
        EdgeRecord.from_dict(
            {
                "edge": 42,
                "text": "t",
                "tokens": [],
                "tok_pos": "0",
            }
        )


def test_from_dict_invalid_tok_pos_type():
    with pytest.raises(TypeError, match="str or Hyperedge"):
        EdgeRecord.from_dict(
            {
                "edge": "a/C",
                "text": "t",
                "tokens": [],
                "tok_pos": 42,
            }
        )
