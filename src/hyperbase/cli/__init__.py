import argparse
import sys


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="hyperbase",
        description="Hyperbase CLI",
    )
    subparsers = parser.add_subparsers(dest="command")

    # --- stats subcommand --------------------------------------------------
    stats_parser = subparsers.add_parser(
        "stats",
        help="Print statistics about a JSONL edge-records file",
    )
    stats_parser.add_argument(
        "file",
        type=str,
        help="Path to a .jsonl edge-records file",
    )
    stats_parser.add_argument(
        "--bins",
        type=int,
        default=None,
        help="Number of histogram bins (default: auto)",
    )

    # --- dedup subcommand --------------------------------------------------
    dedup_parser = subparsers.add_parser(
        "dedup",
        help="Remove duplicate sentences from a JSONL edge-records file",
    )
    dedup_parser.add_argument(
        "file",
        type=str,
        help="Path to a .jsonl edge-records file",
    )
    dedup_parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Output .jsonl path (required unless --in-place)",
    )
    dedup_parser.add_argument(
        "--in-place",
        action="store_true",
        help="Overwrite the input file in place",
    )

    # --- shuffle subcommand ------------------------------------------------
    shuffle_parser = subparsers.add_parser(
        "shuffle",
        help="Randomly shuffle the lines of a JSONL edge-records file",
    )
    shuffle_parser.add_argument(
        "file",
        type=str,
        help="Path to a .jsonl edge-records file",
    )
    shuffle_parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Output .jsonl path (required unless --in-place)",
    )
    shuffle_parser.add_argument(
        "--in-place",
        action="store_true",
        help="Overwrite the input file in place",
    )
    shuffle_parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for a reproducible shuffle (default: random)",
    )

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "stats":
        from hyperbase.cli.stats import run_stats

        run_stats(args)
        sys.exit(0)

    if args.command == "dedup":
        from hyperbase.cli.dedup import run_dedup

        run_dedup(args)
        sys.exit(0)

    if args.command == "shuffle":
        from hyperbase.cli.shuffle import run_shuffle

        run_shuffle(args)
        sys.exit(0)
