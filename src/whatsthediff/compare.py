"""Read worksheets in address order. Never execute a formula or write to a workbook."""
from __future__ import annotations

from collections import Counter
from contextlib import ExitStack, closing
from dataclasses import asdict, dataclass, field
from datetime import date, time, timedelta
from decimal import Decimal
from importlib.resources import files
from tempfile import NamedTemporaryFile
from itertools import zip_longest
from math import isfinite
from pathlib import Path
from zipfile import BadZipFile
import json

from openpyxl import load_workbook
from openpyxl.formula.translate import Translator, TranslatorError
from openpyxl.formula.tokenizer import TokenizerError
from openpyxl.utils import get_column_letter
from openpyxl.utils.cell import coordinate_from_string
from openpyxl.worksheet.formula import ArrayFormula, DataTableFormula


@dataclass(frozen=True, slots=True)
class Value:
    kind: str
    value: str | int | float | bool


@dataclass(frozen=True, slots=True)
class Cell:
    formula: str | None
    result: Value | None


@dataclass(frozen=True, slots=True)
class Change:
    sheet: str
    address: str
    category: str
    action: str
    before: Cell | None
    after: Cell | None


@dataclass(frozen=True, slots=True)
class Sheet:
    name: str
    status: str
    data: int
    formulas: int
    results: int
    missing_results: int
    hardcoded: int = 0

    @property
    def cells(self) -> int:
        return self.data + self.formulas + self.results


@dataclass(frozen=True, slots=True)
class Report:
    before: str
    after: str
    sheets: tuple[Sheet, ...]
    changes: tuple[Change, ...]
    tolerance: float
    context: tuple[tuple[str, str, Cell, Cell], ...] = field(default=(), repr=False)
    omitted: int = 0

    @property
    def summary(self) -> dict[str, int]:
        return dict(
            cells=len(self.changes),
            data=sum(s.data for s in self.sheets),
            formulas=sum(s.formulas for s in self.sheets),
            hardcoded=sum(c.action == "Formula to value" for c in self.changes),
            results=sum(s.results for s in self.sheets),
            missing_results=sum(s.missing_results for s in self.sheets),
            sheets_added=sum(s.status == "Added" for s in self.sheets),
            sheets_removed=sum(s.status == "Removed" for s in self.sheets),
        )

    def __str__(self) -> str:
        s = self.summary
        lines = [f"{self.before} → {self.after}", f"Changed cells    {s['cells']:,}",
                 f"{'Worksheet':<24} {'Status':<12}{'Data':>10}{'Formulas':>12}{'Result only':>14}{'Total':>10}"]
        for sheet in self.sheets:
            lines.append(f"{sheet.name:<24} {sheet.status:<12}{sheet.data:>10,}"
                         f"{sheet.formulas:>12,}{sheet.results:>14,}{sheet.cells:>10,}")
        lines.append(f"{'Total':<37}{s['data']:>10,}{s['formulas']:>12,}{s['results']:>14,}{s['cells']:>10,}")
        if s["hardcoded"]:
            fixed = [f"{c.sheet}!{c.address}" for c in self.changes if c.action == "Formula to value"]
            suffix = " …" if len(fixed) > 4 else ""
            lines.append(f"Formulas replaced by fixed values    {len(fixed):,}    "
                         + ", ".join(fixed[:4]) + suffix)
        if s["missing_results"]:
            lines.append("Formula cells with unavailable saved results    {missing_results:,}".format(**s))
        if self.tolerance:
            lines.append(f"Absolute numeric tolerance    {self.tolerance}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        # The public change log excludes surrounding values, even in a full grid report.
        return dict(before=self.before, after=self.after, tolerance=self.tolerance,
                    sheets=tuple(dict(asdict(s), cells=s.cells) for s in self.sheets), changes=tuple(map(asdict, self.changes)),
                    summary=self.summary, patterns=_patterns(self.changes))

    def to_html(self, path: str | Path) -> Path:
        """Write a searchable, self-contained HTML file. No spreadsheet content is executable."""
        target = Path(path)
        if target.suffix.lower() != ".html":
            raise ValueError("Choose an .html file for the report")
        page = files(__package__).joinpath("report.html").read_text(encoding="utf-8")
        payload = self.to_dict()
        payload["omitted"] = self.omitted
        payload["context"] = []
        for sheet, address, left, right in self.context:
            # A tolerance or a missing cached result can leave two different display values.
            row = [sheet, address, asdict(left)]
            if left != right:
                row.append(asdict(right))
            payload["context"].append(row)

        # Keep large numeric identifiers exact across JavaScript's integer limit.
        def stringify_number(cell):
            if cell and cell["result"] and cell["result"]["kind"] == "number":
                cell["result"]["value"] = str(cell["result"]["value"])

        for change in payload["changes"]:
            stringify_number(change["before"])
            stringify_number(change["after"])
        for row in payload["context"]:
            for cell in row[2:]:
                stringify_number(cell)
        data = json.dumps(payload, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
        # Replace the destination, never follow an existing link into an input file.
        f = NamedTemporaryFile("w", encoding="utf-8", dir=target.parent, delete=False)
        tmp = Path(f.name)
        try:
            with f:
                f.write(page.replace("<!--DATA-->", data))
            tmp.replace(target)
        finally:
            tmp.unlink(missing_ok=True)
        return target


def _value(cell) -> Value | None:
    if cell is None or cell.value is None:
        return None
    v = cell.value
    if cell.data_type == "e":
        return Value("error", v)
    if isinstance(v, bool):
        return Value("boolean", v)
    if isinstance(v, (int, float)):
        return Value("number", v)
    if isinstance(v, (date, time)):
        return Value("date" if isinstance(v, date) else "time", v.isoformat())
    if isinstance(v, timedelta):
        return Value("duration", str(v))
    return Value("text", str(v))


def _cell(raw, saved) -> Cell | None:
    if raw is None or raw.value is None:
        return None
    if raw.data_type != "f":
        return Cell(None, _value(raw))
    formula = raw.value
    if isinstance(formula, ArrayFormula):
        formula = f"{formula.text}  [array {formula.ref}]"
    elif isinstance(formula, DataTableFormula):
        formula = "TABLE " + json.dumps(dict(formula), sort_keys=True)
    return Cell(formula, _value(saved))


def _equal(a: Value | None, b: Value | None, tolerance: float) -> bool:
    if a is None or b is None or a.kind != b.kind:
        return a == b
    if a.kind == "number" and tolerance:
        return abs(Decimal(str(a.value)) - Decimal(str(b.value))) <= Decimal(str(tolerance))
    return a.value == b.value


def _classify(a: Cell | None, b: Cell | None, tolerance: float):
    left = a.formula if a else None
    right = b.formula if b else None
    if left != right:
        if left and right:
            return "formula", "Formula edited"
        if left:
            return "formula", "Formula to value" if b else "Formula cleared"
        return "formula", "Value to formula" if a else "Formula added"
    if left:
        if a.result is not None and b.result is not None and not _equal(a.result, b.result, tolerance):
            return "result", "Result only"
    elif a is None or b is None:
        if a or b:
            return "data", "Value added" if b else "Value cleared"
    elif not _equal(a.result, b.result, tolerance):
        return "data", "Value edited"
    return None


def _rows(book, cache, name):
    raw, saved = book[name], cache[name]
    # Ignore stale dimensions and avoid padding each row to the widest formatted column.
    raw.reset_dimensions()
    saved.reset_dimensions()
    for row, results in zip(raw.rows, saved.rows, strict=True):
        yield tuple(_cell(a, b) for a, b in zip(row, results, strict=True))


def _open(path, stack, *, saved=False):
    if path.suffix.lower() not in {".xlsx", ".xlsm"}:
        raise ValueError(f"{path.name} requires conversion to .xlsx or .xlsm")
    try:
        return stack.enter_context(closing(load_workbook(
            path, read_only=True, data_only=saved, keep_links=False)))
    except BadZipFile as exc:
        raise ValueError(f"Cannot open {path.name}. Use an intact, unencrypted Excel workbook.") from exc


def compare(before: str | Path, after: str | Path, *, tolerance: float = 0,
            context_limit: int = 50_000) -> Report:
    """Match exact worksheet names and A1 addresses, including hidden worksheets.

    Keep up to context_limit surrounding populated cells for the HTML grids.
    Use zero to exclude these cells from the report entirely.
    """
    if not isfinite(tolerance) or tolerance < 0:
        raise ValueError("Tolerance must be finite and non-negative")
    if isinstance(context_limit, bool) or not isinstance(context_limit, int) or context_limit < 0:
        raise ValueError("context_limit must be a non-negative integer")
    context, omitted = [], 0
    paths = Path(before), Path(after)
    sheets, changes = [], []
    with ExitStack() as stack:
        old, new = (_open(path, stack) for path in paths)
        caches = [_open(path, stack, saved=True) for path in paths]
        names = [[s.title for s in book.worksheets] for book in (old, new)]
        for name in dict.fromkeys(names[0] + names[1]):
            counts = Counter()
            missing = 0
            left = _rows(old, caches[0], name) if name in names[0] else ()
            right = _rows(new, caches[1], name) if name in names[1] else ()
            for row, (lrow, rrow) in enumerate(zip_longest(left, right, fillvalue=()), 1):
                for col, (a, b) in enumerate(zip_longest(lrow, rrow), 1):
                    if not a and not b:
                        continue
                    if any(c and c.formula and c.result is None for c in (a, b)):
                        missing += 1
                    diff = _classify(a, b, tolerance)
                    if diff:
                        category, action = diff
                        counts[category] += 1
                        if action == "Formula to value":
                            counts["hardcoded"] += 1
                        changes.append(Change(name, f"{get_column_letter(col)}{row}",
                                              category, action, a, b))
                    elif len(context) < context_limit:
                        context.append((name, f"{get_column_letter(col)}{row}", a, b))
                    else:
                        omitted += 1
            status = "Changed" if counts else "Unchanged"
            if name not in names[0]:
                status = "Added"
            elif name not in names[1]:
                status = "Removed"
            sheets.append(Sheet(name, status, counts["data"], counts["formula"],
                                counts["result"], missing, counts["hardcoded"]))
    return Report(paths[0].name, paths[1].name, tuple(sheets), tuple(changes), tolerance,
                  tuple(context), omitted)


def _patterns(changes):
    """Summarise consecutive edits copied down a column. Preserve every original formula."""
    runs, active = [], {}
    for c in changes:
        if c.action != "Formula edited":
            continue
        col, row = coordinate_from_string(c.address)
        key = (c.sheet, col)
        previous = active.get(key)
        if previous and row == previous[0] + 1:
            _, prev, run = previous
            try:
                match = all(Translator(x.formula, origin=prev.address).translate_formula(c.address)
                            == y.formula for x, y in ((prev.before, c.before), (prev.after, c.after)))
            except (ValueError, IndexError, TypeError, TokenizerError, TranslatorError):
                match = False
            if match:
                run["end"] = c.address
                run["count"] += 1
                active[key] = row, c, run
                continue
        run = dict(sheet=c.sheet, start=c.address, end=c.address, count=1)
        runs.append(run)
        active[key] = row, c, run
    return [r for r in runs if r["count"] > 1]
