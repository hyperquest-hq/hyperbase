import argparse

import pytest

from hyperbase.builders import hedge
from hyperbase.cli.stats import (
    _TYPE_NAMES,
    _fmt,
    _histogram_buckets,
    _pct,
    _table,
    collect_stats,
    render_stats,
    run_stats,
)
from hyperbase.edge_record import EdgeRecord


def _line(edge: str, tokens: list[str], failed: bool = False, errors=None) -> str:
    pr = EdgeRecord(
        edge=hedge(edge),
        text=" ".join(tokens),
        tokens=tokens,
        tok_pos=hedge(edge),
        failed=failed,
        errors=errors or [],
    )
    return pr.to_json()


def _sample_file(path) -> str:
    lines = [
        _line("(is/P hyperbase/C great/C)", ["hyperbase", "is", "great"]),
        _line("(is/P (super/M great/C) it/C)", ["super", "great", "it"]),
        _line("(of/B capital/C france/C)", ["capital", "of", "france"]),
        _line("(failed/C)", ["garble"], failed=True, errors=["no valid parse"]),
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


# --- pure helpers ---------------------------------------------------------


def test_pct():
    assert _pct(1, 2) == "50.0%"
    assert _pct(1, 0) == "0.0%"


def test_fmt_trims_whole_floats():
    assert _fmt(4.0) == "4"
    assert _fmt(3) == "3"
    assert _fmt(3.5) == "3.50"


def test_type_names_cover_edge_types():
    assert _TYPE_NAMES["C"] == "Concept"
    assert _TYPE_NAMES["R"] == "Relation"


def test_histogram_one_bin_per_integer_for_small_range():
    buckets = _histogram_buckets([3, 4, 4, 6], bins=None)
    assert buckets == [(3, 3, 1), (4, 4, 2), (5, 5, 0), (6, 6, 1)]


def test_histogram_respects_explicit_bins():
    buckets = _histogram_buckets([3, 4, 4, 6], bins=2)
    assert buckets == [(3, 4, 3), (5, 6, 1)]
    # every value is accounted for exactly once
    assert sum(c for _, _, c in buckets) == 4


def test_histogram_caps_bins_for_wide_range():
    values = list(range(0, 101))
    buckets = _histogram_buckets(values, bins=None)
    assert len(buckets) <= 20
    assert sum(c for _, _, c in buckets) == len(values)


def test_table_aligns_columns_and_rules_off_groups():
    lines = _table(
        [["a", "1"], None, ["total", "100"]], header=["Name", "N"], right=(1,)
    )
    assert lines == [
        "Name     N",
        "----------",
        "a        1",
        "----------",
        "total  100",
    ]


def test_table_without_header_left_aligns_and_strips_trailing_space():
    assert _table([["File", "x"], ["Records", ""]]) == ["File     x", "Records"]


# --- collecting and rendering ----------------------------------------------


def test_collect_stats_counts(tmp_path):
    path = tmp_path / "sample.jsonl"
    _sample_file(path)
    with open(path, "a", encoding="utf-8") as f:
        f.write("not json\n\n")
    stats = collect_stats(path)
    counts = (stats.total, stats.successful, stats.failed, stats.malformed)
    assert counts == (5, 3, 1, 1)
    assert stats.types == {"R": 2, "C": 1}
    assert stats.errors == {"no valid parse": 1}
    assert stats.token_counts == [3, 3, 3]


def test_render_stats_sections(tmp_path):
    path = tmp_path / "sample.jsonl"
    _sample_file(path)
    report = render_stats(collect_stats(path))
    titles = [
        "Edge records",
        "Duplicate sentences",
        "Summary statistics",
        "Edge size distribution",
        "Edge depth distribution",
        "Edge types",
        "Failures (1)",
    ]
    lines = report.splitlines()
    for title in titles:
        i = lines.index(title)
        assert lines[i + 1] == "=" * len(title)
    assert "Records     4" in lines
    assert "Successful  3 (75.0%)" in lines
    assert "Relation (R)      2  66.7%" in lines
    assert "\x1b" not in report  # plain text, no terminal escapes


def test_render_stats_lists_repeated_sentences(tmp_path):
    path = tmp_path / "dup.jsonl"
    line = _line("(is/P hyperbase/C great/C)", ["hyperbase", "is", "great"])
    path.write_text(f"{line}\n{line}\n", encoding="utf-8")
    lines = render_stats(collect_stats(path)).splitlines()
    i = lines.index("Most duplicated sentences")
    assert lines[i + 2 : i + 5] == [
        "Count  Sentence",
        "-" * len("Count  hyperbase is great"),
        "    2  hyperbase is great",
    ]


# --- run_stats end to end -------------------------------------------------


def test_run_stats_reports_counts(tmp_path, capsys):
    path = _sample_file(tmp_path / "sample.jsonl")
    run_stats(argparse.Namespace(file=path, bins=None))
    out = capsys.readouterr().out
    assert "Records" in out
    assert "Successful" in out
    assert "Failures" in out


def test_run_stats_missing_file_exits(tmp_path, capsys):
    missing = tmp_path / "nope.jsonl"
    with pytest.raises(SystemExit) as exc:
        run_stats(argparse.Namespace(file=str(missing), bins=None))
    assert exc.value.code == 1
    assert "file not found" in capsys.readouterr().err


def test_run_stats_empty_file(tmp_path, capsys):
    path = tmp_path / "empty.jsonl"
    path.write_text("", encoding="utf-8")
    run_stats(argparse.Namespace(file=str(path), bins=None))
    assert "No edge records found" in capsys.readouterr().out
