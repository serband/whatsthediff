# whatsthediff

*For when `final.xlsx` and `final_FINAL.xlsx` disagree.*

Compare two Excel workbooks in Python. See which values changed, which formulas were edited and which formulas stayed the same but returned different saved results. Open the comparison side by side in your browser. No Excel installation required.

> Why this tool? Because no one knows which version of M365 ships with Spreadsheet Compare

[![Side-by-side comparison of Orders!E7 showing the formula =B7*C7 replaced by 18000, with the same displayed value in both workbooks](https://raw.githubusercontent.com/serband/whatsthediff/main/docs/comparison.png)](https://raw.githubusercontent.com/serband/whatsthediff/main/docs/comparison.png)

## Use it in your browser

[Open whatsthediff](https://serband.github.io/whatsthediff/) and choose **Run in your browser** or **Download the offline edition**. Both run on your device without uploading workbooks. No Python installation required.

Choose **Try example** to see the comparison above. **Save HTML report** saves the results as a separate file.

## Quick start

With Python 3.10 or later, run

```sh
python -m pip install whatsthediff
python -m whatsthediff "before.xlsx" "after.xlsx" -o "comparison.html"
```

Keep the quotes when a filename or folder contains spaces. For example,

```sh
python -m whatsthediff "Budget 2025.xlsx" "Budget 2026.xlsx" -o "Budget Comparison.html"
```

Open the HTML file you named after `-o` in your browser. Select **Summary** for the whole workbook, then click a count to jump to those changes. Use **Copy summary** to copy the table and paste it into Excel.

## The total still looks right

In the [example workbooks](https://github.com/serband/whatsthediff/tree/main/tests/fixtures), someone replaced `=B7*C7` in `Orders!E7` with `18000`. Both files show 18,000. Only one will update when B7 changes.

| Worksheet | Status | Data | Formulas | Results only | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| Orders | Changed | 2 | 4 | 1 | 7 |
| Packing | Changed | 3 | 0 | 2 | 5 |
| Contacts | Unchanged | 0 | 0 | 0 | 0 |
| Pickup | Added | 4 | 0 | 0 | 4 |
| **Workbook** | | **9** | **4** | **3** | **16** |

Each changed cell counts once. The hardcoded value in E7 is one of the four formula changes. **Results only** means the formula text stayed the same and its saved result changed.

## Use it in Python

```python
from whatsthediff import compare

report = compare("before.xlsx", "after.xlsx")
print(report)
report.to_html("comparison.html")
```

Use `report.summary` for totals, `report.sheets` for the breakdown by worksheet and `report.changes` for individual cells.

## Before you compare

- Use trusted, unencrypted `.xlsx` or `.xlsm` files. Processing stays local. The tool reads saved results without running formulas or macros. Recalculate and save both workbooks first if you need current results.
- Sheets match by name and cells by address. Sorting or inserting rows can produce many differences. Formatting, charts, comments and VBA are outside the comparison.
- **Before sharing the HTML**, remember it includes all changes and up to 50,000 other populated cells, including cells on hidden sheets. Filters only change the view. Use `--changes-only` or `context_limit=0` to omit unchanged cells.

[User guide](https://github.com/serband/whatsthediff/blob/main/GUIDE.md) · [MIT licence](https://github.com/serband/whatsthediff/blob/main/LICENSE)
