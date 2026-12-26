"""Command-line entry point."""
import argparse
import sys
from pathlib import Path
from xml.etree.ElementTree import ParseError

from openpyxl.utils.exceptions import InvalidFileException

from . import compare


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compare two local Excel workbooks.")
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="Write a self-contained HTML report")
    parser.add_argument("--tolerance", type=float, default=0, help="Absolute numeric tolerance")
    parser.add_argument("--changes-only", action="store_true",
                        help="Exclude unchanged cell contents from the HTML file")
    parser.add_argument("--check", action="store_true", help="Exit 1 on differences")
    args = parser.parse_args(argv)
    try:
        diff = compare(args.before, args.after, tolerance=args.tolerance,
                       context_limit=50_000 if args.output and not args.changes_only else 0)
        if args.output:
            diff.to_html(args.output)
        print(diff)
        if args.output:
            print(f"Report saved to {args.output}")
    except (OSError, ValueError, ParseError, KeyError, InvalidFileException) as exc:
        print(f"whatsthediff: {exc}", file=sys.stderr)
        return 2
    return int(args.check and any(s.status != "Unchanged" for s in diff.sheets))


if __name__ == "__main__":
    raise SystemExit(main())
