# PDF Forms and Advanced Operations Reference

Load this file BEFORE filling PDF forms, performing PII redaction, or using
advanced features (pypdfium2, JavaScript libraries, content-stream operations).

---

## PDF Form Filling

### Detecting Form Type

Before filling, determine whether the form uses AcroForms or XFA:

```python
from pypdf import PdfReader

reader = PdfReader("form.pdf")
fields = reader.get_fields()
if fields:
    print("AcroForm fields:", list(fields.keys()))
else:
    # Check for XFA (XML Forms Architecture — used by Adobe LiveCycle)
    if "/XFA" in reader.trailer.get("/Root", {}).get("/AcroForm", {}):
        print("XFA form — pypdf cannot fill; use pdf-lib or Adobe SDK")
    else:
        print("No form fields detected — PDF is not a form")
```

XFA forms are common in government procurement templates (ISVS, datové schránky
exports). pypdf cannot fill XFA forms — use the pdf-lib JavaScript approach
below or notify the user.

### Filling AcroForms with pypdf

```python
from pypdf import PdfReader, PdfWriter

reader = PdfReader("contract_form.pdf")
writer = PdfWriter()
writer.append(reader)

# List available fields first (do this once to map field names)
fields = reader.get_fields()
for name, field in fields.items():
    print(f"  {name}: type={field.field_type}, value={field.value}")

# Fill fields by exact name
writer.update_page_form_field_values(
    writer.pages[0],
    {
        "Contractor_Name": "Novák s.r.o.",
        "Contract_Date": "2026-08-05",
        "Contract_Value": "150 000 Kč",
    }
)

# Flatten the form (lock fields — prevents editing after submission)
# Set flatten=True only when the form is final; flattening is irreversible
with open("contract_form_filled.pdf", "wb") as f:
    writer.write(f)
```

**Flatten vs non-flatten**: Flattening converts form fields to static content
(they can no longer be edited). Use flatten=True for final contract submissions;
leave unflattened when the form may be revised.

### Multi-page Forms

`update_page_form_field_values` applies to one page at a time. For multi-page
forms, iterate over pages:

```python
for page in writer.pages:
    writer.update_page_form_field_values(page, field_values)
```

Some AcroForm templates define fields at the document level, not per-page. If
per-page filling produces no result, use:

```python
writer.update_named_dest_page_form_field_values(field_values)
```

---

## PII Redaction — Content Removal

Visual overlays and merely saving `/Redact` annotations are NOT redaction.
pikepdf does not apply those annotations by saving the file. Use a library that
actually removes the intersecting content, then verify the saved result.

### Version and scope

The example below uses PyMuPDF's `add_redact_annot()` followed by
`apply_redactions(images=2, graphics=2, text=0)` and a full save with garbage
collection. These arguments are verified against the
[PyMuPDF 1.24.2 implementation](https://github.com/pymupdf/PyMuPDF/blob/1.24.2/src/utils.py#L4140-L4159)
and [versioned redaction documentation](https://github.com/pymupdf/PyMuPDF/blob/1.24.2/docs/page.rst).
Use the consumer's compatible pin and approved library license; do not install
or upgrade to latest implicitly.

Before running:

1. Detect candidate PII, including multi-word/wrapped values, and confirm the
   intended redaction scope. Regex hits alone do not prove complete coverage.
2. Derive reviewed regions from this exact source PDF in **PyMuPDF's unrotated
   page coordinates**, with zero-based page indices. Do not pass pdfplumber
   boxes through unchanged: its `top`/`bottom` values are measured from the top;
   crop offsets, page rotation, and OCR pixel-to-page scaling must be accounted
   for. Render a preview to confirm each region before applying it.
3. Agree to produce a new sanitized publication copy. The example also scrubs
   metadata, embedded/attached files, hidden text, JavaScript, links, form values,
   and annotation responses; confirm that removal before executing it.
   Preserve the signed original, since PDF editing invalidates signatures.

### Apply confirmed regions

```python
from pathlib import Path
import fitz  # PyMuPDF


def redact_regions(input_path: str, output_path: str, regions: dict[int, list[tuple]]) -> int:
    """Apply reviewed regions; output must be a new, unused path."""
    if Path(output_path).exists():
        raise FileExistsError(output_path)
    count = 0
    with fitz.open(input_path) as pdf:
        for page_index, boxes in regions.items():
            page = pdf[page_index]
            for box in boxes:
                page.add_redact_annot(fitz.Rect(box), fill=(0, 0, 0))
                count += 1
            # Remove intersecting text, image pixels, and vector graphics.
            page.apply_redactions(images=2, graphics=2, text=0)
        pdf.scrub(redactions=False)
        pdf.save(output_path, garbage=4, deflate=True, incremental=False)
    return count
```

`images=2` replaces intersecting image pixels. An original image reused elsewhere
can remain referenced in the file: inspect/redact every affected use, or do not
claim the source image is gone. `graphics=2` removes overlapping vector graphics;
review collateral removal of borders, signatures, or nearby content.

### Verification before delivery

Reopen the saved file independently. Confirm the selected values are absent from
text extraction/search and the rendered page; run OCR on raster content. Inspect
all pages, reused image objects, metadata, form values, annotations, and attachments
for residual PII. A clean text search alone cannot validate a scanned PDF. A zero
region count is not evidence that the file contains no PII.

Do not deliver the output as redacted when any layer is unverified or a match
remains. Keep the original and the review/audit record; log page/region counts and
provenance, not secret values or raw PII. Content removal is not by itself a
certification of GDPR compliance.

This tiny synthetic check catches the visual-overlay/unapplied-annotation failure
without using a private contract; it does not replace image/OCR and ancillary-data
verification for a real document:

```python
from tempfile import TemporaryDirectory
from pathlib import Path
import fitz

with TemporaryDirectory() as tmp:
    source = str(Path(tmp) / "source.pdf")
    output = str(Path(tmp) / "redacted.pdf")
    secret = "private@example.test"
    with fitz.open() as pdf:
        page = pdf.new_page()
        page.insert_text((72, 72), "Keep this public text.")
        page.insert_text((72, 100), secret)
        pdf.save(source)
    with fitz.open(source) as pdf:
        regions = {0: [tuple(rect) for rect in pdf[0].search_for(secret)]}
    assert redact_regions(source, output, regions) == 1
    with fitz.open(output) as pdf:
        text = pdf[0].get_text()
        assert secret not in text
        assert "Keep this public text." in text
    with fitz.open(source) as pdf:
        assert secret in pdf[0].get_text()
```

---

## pypdfium2 (Advanced Use Cases)

pypdfium2 is a Python binding to the PDFium rendering engine (used in Chrome).
Use it when:
- Rendering contract PDFs to high-fidelity images (better than pdf2image for
  PDFs with complex graphics or unusual fonts)
- Accessing JavaScript-based PDF forms (pypdfium2 executes embedded JS)
- Extracting text with accurate reading order from complex layouts

```bash
pip install pypdfium2
```

```python
import pypdfium2 as pdfium

pdf = pdfium.PdfDocument("complex_contract.pdf")
page = pdf[0]

# Render to bitmap at 300 DPI (scale = DPI / 72.0)
bitmap = page.render(scale=300/72, rotation=0)
pil_image = bitmap.to_pil()

# Extract text with reading-order guarantee
text_page = page.get_textpage()
print(text_page.get_text_range())  # reading-order text
```

pypdfium2 does not support writing PDFs. Use pypdf for write operations.

---

## pdf-lib (JavaScript — for Node.js or browser environments)

Use pdf-lib when the contract workflow runs in a JavaScript environment
(browser form, Node.js API) or when the form uses XFA that Python cannot fill.

```javascript
import { PDFDocument, rgb } from 'pdf-lib';
import fs from 'fs';

async function fillForm(inputPath, outputPath, fieldValues) {
  const pdfBytes = fs.readFileSync(inputPath);
  const pdfDoc = await PDFDocument.load(pdfBytes);
  const form = pdfDoc.getForm();

  for (const [fieldName, value] of Object.entries(fieldValues)) {
    try {
      const field = form.getTextField(fieldName);
      field.setText(value);
    } catch (e) {
      console.warn(`Field not found: ${fieldName}`);
    }
  }

  const filledBytes = await pdfDoc.save();
  fs.writeFileSync(outputPath, filledBytes);
}
```

pdf-lib supports flattening via `form.flatten()` before `pdfDoc.save()`.

---

## Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `PdfReadError: EOF marker not found` | Truncated download or corrupt transfer | `qpdf --linearize input.pdf output.pdf` to repair |
| Redaction annotation still present but text extractable | Redaction was marked, not applied | Use `apply_redactions()` and verify a full, garbage-collected output save |
| Form fields not updated after `update_page_form_field_values` | Multi-page form with document-level fields | Use `update_named_dest_page_form_field_values` |
| XFA form — `get_fields()` returns `None` | pypdf cannot handle XFA | Use pdf-lib or notify user |
| Redacted PII remains in an image, OCR layer, metadata, or attachment | Incomplete scope or reused data | Inspect/remove every affected representation; do not deliver as redacted until verified |
| pypdfium2 import error on macOS ARM | Binary incompatibility | `pip install pypdfium2 --force-reinstall` |
