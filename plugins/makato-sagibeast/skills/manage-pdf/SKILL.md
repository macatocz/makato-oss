---
name: manage-pdf
description: >-
  Use this skill whenever the user wants to do anything with PDF files in a
  contract management context. Covers: reading or extracting clauses and
  structured data from contract PDFs, OCR on scanned invoices or signed
  contracts, PII redaction for data-protection compliance, combining or
  splitting contract documents, filling PDF forms, adding watermarks or
  encryption, and creating PDFs from contract data. Trigger keywords: .pdf,
  extract clauses, scanned invoice, OCR contract, redact PII, fill form,
  merge PDFs, split pages, watermark, encrypt PDF, contract document.
version: "1.1.1"
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
metadata:
  authors: [makato-sagibeast]
  last_updated: "2026-12-15"
  argument-hint: "<pdf_file_path> [task description]"
---

# manage-pdf

## Mindset

Contract PDFs are **evidence artifacts** — they record commitments, prices, and
signatures. Every operation must preserve fidelity: text extraction must be
character-accurate, redaction must be irreversible (not just visually hidden),
and any output delivered back to a contract workflow must be auditable.

Read-only analysis tasks (extract, OCR, parse tables) are low-consequence.
Destructive tasks (encrypt, password-remove, redact, overwrite) are
**high-consequence** — prefer writing to a new file and confirming before
discarding the original.

Choose the operation and relevant pages before loading recipes or checking tools.
Inspect mixed PDFs per page; a text layer on page 1 does not classify the whole file.
Use compatible installed/pinned libraries, not automatic latest upgrades. Editing a
signed PDF can invalidate digital signatures — preserve the signed original.

---

## Library Selection Decision Tree

```text
Merge/split/rotate/encrypt/watermark → pypdf
Fill a form → advanced reference (detect AcroForm vs XFA)
Create a PDF from contract data → reportlab
Redact PII → PyMuPDF; OCR only if needed to locate/verify scanned content
Extract text/tables/clauses:
  Scanned page → pytesseract + pdf2image (OCR reference)
  Native page needing layout/tables/clauses → pdfplumber (native-extraction reference)
  Native page needing plain text only → pdftotext
```

Key rule: **never mix pdfplumber and pypdf in the same write operation.**
pdfplumber is read-only; pypdf is the write layer. Attempting to save a
pdfplumber object via pypdf produces a corrupt file with no error.

---

## Operation Routing

Load only the reference for the requested operation; skip the others unless the
task crosses into that operation.

| Operation | Reference | Inline safeguards |
|---|---|---|
| Native clauses or invoice tables | [native-extraction.md](references/native-extraction.md) | Preserve page provenance and reading order; calibrate crops/tolerances against the actual layout |
| Scanned contract/invoice OCR | [ocr-contract-patterns.md](references/ocr-contract-patterns.md) | 300 DPI minimum for normal contract text, 400 for small print; `--psm 6` for prose, `--psm 4` for line items; use appropriate language packs |
| PII redaction | [pdf-forms-and-advanced.md](references/pdf-forms-and-advanced.md) | Confirm detection/scope, remove underlying text/image/vector content, save a new file, then verify removal |

### Redaction is content removal, not a visual overlay

Black rectangles and unapplied `/Redact` annotations leave recoverable content.
Regex matches are candidates, not confirmed PII or coordinate mappings. Before any
redaction, load the advanced reference's detection/coordinate, application, and
verification guidance. Its PyMuPDF pattern calls `apply_redactions()`; merely
saving annotations with pikepdf does not apply them.

Confirm coordinates against the same source/version of the PDF, including crop
and rotation. For scans, redact the image pixels as well as any OCR text layer.
Reopen the output, check extracted text and rendered/OCR content, and inspect
metadata, forms, annotations, attachments, and reused images for residual PII.
Do not deliver it as redacted if removal cannot be verified. Preserve the original
and log counts/provenance, never raw PII.

---

## Standard Operations

| Operation | Reference | Safeguards |
|---|---|---|
| Merge / split / rotate | [standard-operations.md](references/standard-operations.md) | Confirm page order/range and use pypdf's write layer; no OCR/PII recipe needed |
| Encryption / authorized password removal | [standard-operations.md](references/standard-operations.md) | Always a new file; AES at least 128-bit; verify password/output; no ownership bypass |
| Form filling | [pdf-forms-and-advanced.md](references/pdf-forms-and-advanced.md) | Enumerate fields, distinguish AcroForm/XFA, confirm before irreversible flattening |

For forms, skip the OCR and extraction references unless those operations are also
needed. For creation/watermarks, use the requested output format and installed
library's API; reportlab output must retain source/generation metadata.

---

## Anti-patterns

### NEVER draw a black rectangle over PII and call it "redacted"

**WHY**: pypdf's `add_annotation()` and reportlab overlays write a visual layer
on top of text — they do NOT remove the content stream. Any reader calling
`pdftotext` or pdfplumber on the "redacted" file recovers the original text
verbatim. This creates a GDPR / data-protection liability and a false sense of
security. True redaction requires applying content removal, then verifying the
saved file — see references/pdf-forms-and-advanced.md.

### NEVER call pypdf's `extract_text()` on scanned PDFs and rely on the result

**WHY**: Scanned PDFs have no embedded text layer. `extract_text()` returns an
empty string (or garbage from a thin font layer) without raising an error. The
caller sees an empty result and may wrongly conclude the contract has no text,
skip OCR, and report the document as empty. Inspect text availability and rendered
content on the relevant pages; sparse native text and mixed native/scanned PDFs
need page-scoped judgment, not a first-page character-count threshold.

### NEVER use Unicode subscript/superscript characters in reportlab PDFs

**WHY**: reportlab's built-in Type-1 fonts (Helvetica, Times-Roman, Courier)
do not include Unicode subscript/superscript glyphs (₀₁₂, ⁰¹²). They render
as solid black boxes — not missing-glyph boxes, but solid fill — with no error
or warning during `doc.build()`. The error only surfaces when the PDF is opened.
Use `<sub>` / `<super>` XML tags in `Paragraph` objects instead, or manually
adjust font size and y-position for canvas-drawn text.

### NEVER mix pdfplumber and pypdf in a write pipeline

**WHY**: pdfplumber is a read-only wrapper around pdfminer. A `pdfplumber.PDF`
object cannot be passed to a `pypdf.PdfWriter` — the internal page objects are
incompatible types. Attempting this raises an `AttributeError` that is easy to
misread as a data error. Always read with pdfplumber, then open the same file
independently with `pypdf.PdfReader` for any write step.

### NEVER use qpdf's `--decrypt` to strip passwords you do not own

**WHY**: qpdf can remove 40-bit RC4 encryption without the password; 128-bit
AES contracts require knowing the password. Using `--decrypt` without
`--password` on a 128-bit file silently produces a file that still requires
the password — no error is raised if the decryption appears to complete. Always
verify the output is actually accessible with a blank password before discarding
the original.

### NEVER deliver a contract PDF with formulas or computed values baked in
without source traceability

**WHY**: reportlab writes static text. If you compute a total in Python
(`total = sum(items)`) and render it with `drawString`, the PDF shows the
number with no formula. If the source data changes, the PDF is wrong with no
indication. For contract documents, always include source metadata (e.g., a
footer citing "Generated from invoice_data.json on {date}") so the recipient
knows the document is a point-in-time snapshot.

---

## Error Handling

| Symptom | Likely Cause | Fix |
|---|---|---|
| `extract_text()` returns `""` on every page | Scanned PDF (no text layer) | Route through OCR pipeline |
| pdfplumber table returns `None` | No table detected with current strategy | Try `vertical_strategy: "lines"` |
| reportlab renders black boxes for some chars | Unicode sub/superscripts in font | Use `<sub>`/`<super>` tags |
| pypdf `PdfReadError: EOF marker not found` | Truncated or corrupt PDF | Try `strict=False`; if fails, use `qpdf --linearize` to repair |
| OCR output garbled numbers on invoices | Wrong Tesseract PSM | Use `--psm 4` for single-column invoices |
| Redacted text/image still recoverable | Overlay/unapplied annotation, retained image, or residual OCR layer | Apply real redactions; inspect all copies/layers and verify the saved output before delivery |
| qpdf decrypt appears to succeed but file still prompts for password | 128-bit AES without correct password | Obtain correct password; qpdf cannot brute-force AES |

---

## Quick Reference

| Task | Library | Contract-domain note |
|---|---|---|
| Extract clauses (native PDF) | pdfplumber | Crop headers/footers; use `x_tolerance=2` |
| Extract invoice tables | pdfplumber | Use `text` strategy; tune `snap_tolerance` |
| OCR scanned contracts | pytesseract + pdf2image | 300 DPI; `--psm 6` for body, `--psm 4` for line items |
| PII redaction (GDPR) | PyMuPDF | Apply content removal and verify all affected layers; never a visual overlay |
| Merge contract + annexes | pypdf | Use `writer.append()` not page-by-page loop |
| Fill PDF form | pypdf / pdf-lib | See references/pdf-forms-and-advanced.md |
| Encrypt contract PDF | pypdf | AES at least 128-bit; new file; verify password and output |
| Create PDF from data | reportlab | Static snapshot; include generation metadata footer |
| CLI text dump | pdftotext | `-layout` preserves column alignment |

---

## Output Audit Entry

Emit a JSONL audit entry at session end (required per plugin AGENTS.md):

```json
{"event": "manage-pdf.session_end", "input_file": "<path>",
 "output_file": "<path_or_null>", "operation": "<extract|ocr|redact|merge|split|form|encrypt|create>",
 "pages_processed": 0, "pii_hits": 0}
```
