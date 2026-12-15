# Native Contract PDF Extraction

Load for clause or table extraction from pages with embedded text. Skip for OCR,
redaction, form filling, or page manipulation. Check relevant pages individually:
a mixed PDF can need native extraction on one page and OCR on another.

## Clause headings

Internal PDF text order can interleave columns, headers, and footnotes.
Use pdfplumber's coordinate-aware extraction and calibrate the crop against the
actual document; a fixed 40pt trim must not discard contract terms.

```python
import re
import pdfplumber

CLAUSE_PATTERN = re.compile(r'^(\d+\.\d*)\s+(.+)', re.MULTILINE)


def extract_clauses(pdf_path: str) -> list[dict]:
    clauses = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            body = page.crop((
                page.bbox[0],
                page.bbox[1] + 40,
                page.bbox[2],
                page.bbox[3] - 40,
            ))
            text = body.extract_text(x_tolerance=2, y_tolerance=3) or ""
            for match in CLAUSE_PATTERN.finditer(text):
                clauses.append({
                    "clause_id": match.group(1),
                    "text": match.group(2).strip(),
                    "page": page_num,
                })
    return clauses
```

This pattern detects clause headings, not complete multi-line clause bodies.
When complete clauses are requested, retain continuation text and page provenance;
do not present the heading matches as the full contractual wording.
`x_tolerance=2` and `y_tolerance=3` are starting points for tight Word-export spacing,
not universal layout constants. Compare extracted text with the rendered source.

## Invoice tables

Accounting-system PDFs position text rather than storing semantic table objects.
For text-aligned columns, tune `snap_tolerance` when the default 3pt misses them:

```python
import pdfplumber

with pdfplumber.open("invoice.pdf") as pdf:
    page = pdf.pages[0]
    settings = {
        "vertical_strategy": "text",
        "horizontal_strategy": "text",
        "snap_tolerance": 5,
        "join_tolerance": 3,
    }
    tables = page.extract_tables(table_settings=settings)
```

If a visually obvious table produces no result, check whether it uses ruled lines;
try `vertical_strategy="lines"` and `horizontal_strategy="lines"`. Verify merged
cells, decimal separators, and totals before using the data in a contract workflow.
