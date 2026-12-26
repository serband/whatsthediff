# whatsthediff user guide

*For when `final.xlsx` and `final_FINAL.xlsx` disagree.*

Compare two Excel workbooks in Python. See which values changed, which formulas
were edited and which formulas stayed the same but have different saved results.
The report also flags a formula replaced by its own answer. The total can look
perfect right up until somebody changes an input.

## Quick start

From the repository root, use Python 3.10 or later.

```sh
python -m pip install .
python -m whatsthediff tests/fixtures/original.xlsx tests/fixtures/revised.xlsx -o comparison.html
```

Open `comparison.html` in a browser. The original worksheet is on the left
and the revision is on the right. On a phone the original appears above the
revision. The grids reconstruct cell contents without Excel formatting.

- Select **Summary** to see all worksheets and a workbook total, even if
  Compare has active filters. Click a count to review those changes or
  use **Copy summary** to paste the table into Excel. Hardcoded cells are
  part of the formula count and are counted once in the total.
- Click a result below the grids to select the same address in both files.
  F7 goes to the next difference and Shift + F7 goes back.
- Pick a worksheet tab, use the change checkboxes or search for a cell,
  value or formula. Reset clears the filters. Click a repeated formula edit
  to focus on a whole run of changes.
- Toggle Formulas to see the expressions in the grids. Selecting a cell
  shows its expression in the formula bar. Type an address into either name
  box to jump directly to that cell.
- Toggle Sync scroll for independent scrolling. Drag the divider to resize
  the results pane. Copy sends the filtered results to the clipboard as text.

**Before sharing** the offline report, remember it includes every change
and up to 50,000 other populated cells in workbook order, including hidden
worksheets. Filters only change the view. Use `--changes-only` on the command
line or `compare(a, b, context_limit=0)` in Python to omit surrounding cells.
Diagonal shading indicates an absent sheet or positions where context may
be missing. Reports can contain sensitive values and formulas.

## Python

```python
from whatsthediff import compare

report = compare("before.xlsx", "after.xlsx")
print(report)
report.to_html("changes.html")

for change in report.changes:
    if change.action == "Formula to value":
        print(change.sheet, change.address, change.before.formula, change.after.result.value)
```

Use `report.summary` for counts, `report.sheets` for the per-sheet breakdown and
`report.to_dict()` for JSON-compatible details including formula patterns.
`report.to_html()` replaces an existing HTML file at the supplied destination.

## Reading the results

Each changed address appears once. Repeated edits are grouped in the highlights
without losing the individual cells in the table.

| Category | What counts |
| --- | --- |
| Data | A literal value was added, edited or cleared. Numbers, text, booleans and Excel errors are distinct. |
| Formulas | A formula was added, changed, removed, replaced by a value or introduced in place of a value. A changed result at the same address stays on that row. |
| Results only | The formula is unchanged and both files have saved results that differ. A missing result is reported separately. |

The two small synthetic test files contain **16 changed cells**. Nine are data,
four are formula edits or replacements, and three are result changes only.
On Orders, E4 through E6 now add the extra grams in column D. E7 was pasted
over with 18,000. The value stayed the same and the formula disappeared.

By default all numbers compare exactly. Use `compare(a, b, tolerance=0.01)` or
`--tolerance 0.01` to ignore absolute differences up to and including 0.01.
This never suppresses edits to formula text. For automated checks, `--check`
exits 1 for changes, 0 for no changes and 2 for invalid arguments or input.

## Scope

- Read local, trusted, unencrypted `.xlsx` and `.xlsm` files. Excel is not required.
  No workbook is modified. Macros and formulas are never executed.
- Sheets match by exact name and cells by address, including hidden worksheets.
  A renamed sheet appears as a removal and an addition. All populated cells on
  these sheets contribute to the totals. Row insertions and sorts can generate
  many changes. There is no key-based row alignment.
- For up-to-date saved results, recalculate and save both files in Excel first.
  A blank cache can be indistinguishable from an empty result. The report never
  infers why a result changed. Formula comparisons use the text read by openpyxl,
  including whitespace. Adjacent copies down a column are detected by translating
  relative references. Array and spill output support is limited to what the
  workbook stores at each cell.
- Formatting, sheet order, comments, charts, defined names and VBA are outside
  scope. Excel number formats can affect how dates and times are interpreted.
- Worksheet rows are read incrementally. Shared strings, detected changes and
  the generated report use memory proportional to their size. Set
  `context_limit` to adjust the maximum number of additional cells kept.

Run the tests after installation with `python -m unittest discover -s tests`.
