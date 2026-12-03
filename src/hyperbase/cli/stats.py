"""``hyperbase stats``: summary statistics of an edge-records ``.jsonl`` file.

:func:`collect_stats` reads the file and :func:`render_stats` prints what it
found as plain-text tables, so the output reads the same in a terminal, a pipe
or a log file.
"""

import argparse
import json
import math
import statistics
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from hyperbase.constants import EdgeType
from hyperbase.edge_record import EdgeRecord

# Single-character main type code -> human-readable name (e.g. "C" -> "Concept").
_TYPE_NAMES = {t.value: t.name.title() for t in EdgeType}

# Width (in characters) of the tallest histogram bar.
_BAR_WIDTH = 40
# How many distinct integer values we'll render as one-bin-each before
# switching to fixed-width binning.
_MAX_INT_BINS = 30
_DEFAULT_BINS = 20
# How many distinct error messages to list in the failure breakdown.
_TOP_ERRORS = 10
# How many of the most-repeated sentences to list in the duplicates breakdown.
_TOP_DUPLICATES = 10
# Width to truncate sentences and error messages to.
_TEXT_WIDTH = 80

# A table row: its cells, or None for a rule between groups of rows.
Row = list[str] | None


@dataclass
class FileStats:
    """What :func:`collect_stats` counts in an edge-records file."""

    path: Path
    total: int = 0
    failed: int = 0
    malformed: int = 0
    # Per successful record.
    sizes: list[int] = field(default_factory=list)
    depths: list[int] = field(default_factory=list)
    token_counts: list[int] = field(default_factory=list)
    types: Counter[str] = field(default_factory=Counter)
    # Per failed record.
    errors: Counter[str] = field(default_factory=Counter)
    # Per well-formed record.
    texts: Counter[str] = field(default_factory=Counter)

    @property
    def successful(self) -> int:
        return len(self.sizes)


def run_stats(args: argparse.Namespace) -> None:
    """Read a JSONL edge-records file and print summary statistics."""
    path = Path(args.file).expanduser()
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        sys.exit(1)
    stats = collect_stats(path)
    if stats.total == 0:
        print("No edge records found.")
        return
    print(render_stats(stats, args.bins))


def collect_stats(path: Path) -> FileStats:
    """Count the records of an edge-records file (blank lines are skipped)."""
    stats = FileStats(path)
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            stats.total += 1
            try:
                record = EdgeRecord.from_dict(json.loads(line))
            except Exception:
                stats.malformed += 1
                continue
            stats.texts.update([record.text])
            if record.failed:
                stats.failed += 1
                stats.errors.update(record.errors or ["(no error message)"])
                continue
            edge = record.edge
            stats.sizes.append(edge.size())
            stats.depths.append(edge.depth())
            stats.token_counts.append(len(record.tokens))
            try:
                stats.types.update([edge.mtype()])
            except Exception:
                stats.types.update(["?"])
    return stats


def render_stats(stats: FileStats, bins: int | None = None) -> str:
    """The report for *stats*: one titled table per section."""
    sections = [_overview(stats)]
    total_texts = sum(stats.texts.values())
    if total_texts:
        sections.append(_duplicates(stats.texts, total_texts))
        if any(c > 1 for c in stats.texts.values()):
            sections.append(_top_duplicates(stats.texts))
    if stats.successful:
        sections += [
            _summary(stats.sizes, stats.depths, stats.token_counts),
            _histogram("Edge size distribution", stats.sizes, bins),
            _histogram("Edge depth distribution", stats.depths, bins),
            _types(stats.types, stats.successful),
        ]
    if stats.failed:
        sections.append(_failures(stats.errors, stats.failed))
    return "\n\n".join("\n".join(lines) for lines in sections)


# --- plain-text tables ------------------------------------------------------


def _table(
    rows: list[Row], header: list[str] | None = None, right: tuple[int, ...] = ()
) -> list[str]:
    """*rows* as columns two spaces apart, those in *right* right-aligned.

    A header is ruled off from the rows below it, as is each ``None`` row.
    """
    cells = [r for r in ([header] if header else []) + rows if r is not None]
    widths = [max(len(r[i]) for r in cells) for i in range(len(cells[0]))]
    rule = "-" * (sum(widths) + 2 * (len(widths) - 1))

    def line(row: list[str]) -> str:
        padded = (
            cell.rjust(width) if i in right else cell.ljust(width)
            for i, (cell, width) in enumerate(zip(row, widths, strict=True))
        )
        return "  ".join(padded).rstrip()

    lines = [line(header), rule] if header else []
    lines += [rule if row is None else line(row) for row in rows]
    return lines


def _section(title: str, lines: list[str]) -> list[str]:
    return [title, "=" * len(title), *lines]


def _pct(n: int, d: int) -> str:
    return f"{100 * n / d:.1f}%" if d else "0.0%"


def _fmt(x: float) -> str:
    """Format a stat: whole numbers as ints, everything else to 2 decimals."""
    if isinstance(x, int) or float(x).is_integer():
        return str(int(x))
    return f"{x:.2f}"


def _truncate(text: str, width: int = _TEXT_WIDTH) -> str:
    text = text.replace("\n", " ").strip()
    return text if len(text) <= width else text[: width - 1] + "…"


# --- sections ---------------------------------------------------------------


def _overview(stats: FileStats) -> list[str]:
    rows: list[Row] = [
        ["File", str(stats.path)],
        ["Records", str(stats.total)],
        ["Successful", f"{stats.successful} ({_pct(stats.successful, stats.total)})"],
        ["Failed", f"{stats.failed} ({_pct(stats.failed, stats.total)})"],
    ]
    if stats.malformed:
        rows.append(
            [
                "Malformed lines",
                f"{stats.malformed} ({_pct(stats.malformed, stats.total)})",
            ]
        )
    return _section("Edge records", _table(rows))


def _summary(sizes: list[int], depths: list[int], token_counts: list[int]) -> list[str]:
    columns = (sizes, depths, token_counts)
    rows: list[Row] = [
        [label, *(_fmt(fn(col)) for col in columns)]
        for label, fn in (
            ("Mean", statistics.mean),
            ("Median", statistics.median),
            ("Min", min),
            ("Max", max),
            ("Std dev", statistics.pstdev),
        )
    ]
    ratios = [s / t for s, t in zip(sizes, token_counts, strict=True) if t]
    mean_ratio = statistics.mean(ratios) if ratios else 0.0
    rows += [
        None,
        ["Total", f"{sum(sizes)} atoms", "", f"{sum(token_counts)} tokens"],
        ["Size / tokens", f"{mean_ratio:.2f}", "", ""],
    ]
    header = ["Statistic", "Edge size", "Depth", "Tokens"]
    return _section("Summary statistics", _table(rows, header, right=(1, 2, 3)))


def _histogram_buckets(
    values: list[int], bins: int | None
) -> list[tuple[int, int, int]]:
    """Bucket integer *values* into ``(low, high_inclusive, count)`` tuples."""
    lo, hi = min(values), max(values)
    span = hi - lo + 1
    if bins is None:
        bins = span if span <= _MAX_INT_BINS else _DEFAULT_BINS
    bins = max(1, bins)
    width = max(1, math.ceil(span / bins))

    buckets: list[tuple[int, int, int]] = []
    start = lo
    while start <= hi:
        end = min(start + width - 1, hi)
        count = sum(1 for v in values if start <= v <= end)
        buckets.append((start, end, count))
        start += width
    return buckets


def _histogram(title: str, values: list[int], bins: int | None) -> list[str]:
    buckets = _histogram_buckets(values, bins)
    max_count = max((c for _, _, c in buckets), default=0)
    n = sum(c for _, _, c in buckets)
    rows: list[Row] = []
    for start, end, count in buckets:
        label = str(start) if start == end else f"{start}-{end}"
        bar_len = round(count / max_count * _BAR_WIDTH) if max_count else 0
        rows.append([label, str(count), _pct(count, n), "█" * bar_len])
    header = ["Range", "Count", "%", "Distribution"]
    return _section(title, _table(rows, header, right=(0, 1, 2)))


def _types(types: Counter[str], successful: int) -> list[str]:
    rows: list[Row] = []
    for code, count in types.most_common():
        name = _TYPE_NAMES.get(code, "Unknown" if code == "?" else code)
        rows.append([f"{name} ({code})", str(count), _pct(count, successful)])
    header = ["Type", "Count", "%"]
    return _section("Edge types", _table(rows, header, right=(1, 2)))


def _failures(errors: Counter[str], failed: int) -> list[str]:
    rows: list[Row] = [
        [str(count), _truncate(message)]
        for message, count in errors.most_common(_TOP_ERRORS)
    ]
    remaining = len(errors) - _TOP_ERRORS
    if remaining > 0:
        rows.append(["", f"… and {remaining} more distinct messages"])
    header = ["Count", "Error message"]
    return _section(f"Failures ({failed})", _table(rows, header, right=(0,)))


def _duplicates(texts: Counter[str], total_texts: int) -> list[str]:
    unique = len(texts)
    duplicated = sum(1 for c in texts.values() if c > 1)
    redundant = sum(c - 1 for c in texts.values() if c > 1)
    rows: list[Row] = [
        ["Total sentences", str(total_texts)],
        ["Unique sentences", f"{unique} ({_pct(unique, total_texts)})"],
        [
            "Duplicated sentences",
            f"{duplicated} ({_pct(duplicated, unique)} of unique)",
        ],
        ["Redundant copies", f"{redundant} ({_pct(redundant, total_texts)})"],
    ]
    return _section("Duplicate sentences", _table(rows))


def _top_duplicates(texts: Counter[str]) -> list[str]:
    duplicated = [(t, c) for t, c in texts.most_common() if c > 1]
    rows: list[Row] = [
        [str(count), _truncate(text)] for text, count in duplicated[:_TOP_DUPLICATES]
    ]
    remaining = len(duplicated) - _TOP_DUPLICATES
    if remaining > 0:
        rows.append(["", f"… and {remaining} more duplicated sentences"])
    header = ["Count", "Sentence"]
    return _section("Most duplicated sentences", _table(rows, header, right=(0,)))
