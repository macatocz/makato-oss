# Standard PDF Operations

Load for merge/split/rotate or encryption/password removal. Skip for extraction,
OCR, forms, and redaction. These operations do not require the OCR or PII recipes.
Use the consumer's compatible pinned pypdf; do not install/upgrade implicitly.
Always use a new output file. Obtain approval before discarding an original, and
preserve signed originals: editing a PDF can invalidate its digital signatures.

## Merge and split

```python
from pypdf import PdfReader, PdfWriter

# Merge contract and annexes in the selected order.
writer = PdfWriter()
for pdf_path in ["contract.pdf", "annex-1.pdf", "annex-2.pdf"]:
    writer.append(pdf_path)
with open("merged.pdf", "wb") as f:
    writer.write(f)

# Split: pages 0-4 in Python are pages 1-5 in reader-facing numbering.
writer = PdfWriter()
reader = PdfReader("full_contract.pdf")
for page in reader.pages[0:5]:
    writer.add_page(page)
with open("contract_pages_1_5.pdf", "wb") as f:
    writer.write(f)
```

Confirm the requested page range/order and inspect output page count, orientation,
and form/annotation retention. `writer.append()` is preferred for whole-document
merges; individual `add_page()` calls are appropriate for a selected subset.

## Encryption and authorized password removal

Use AES (128-bit minimum, 256-bit preferred). `use_128bit=True` alone selects legacy
RC4, not AES. The explicit `algorithm` argument below is supported by
[pypdf 3.17.4's pinned implementation](https://github.com/py-pdf/pypdf/blob/3.17.4/pypdf/_writer.py#L1249-L1282).
Check the consumer's pin and AES crypto dependency before use; do not silently
fall back to RC4. Passwords below are variable names supplied from an approved
secret source, not values to print or commit.

```python
from pypdf import PdfReader, PdfWriter

writer = PdfWriter()
writer.append("contract.pdf")
writer.encrypt(
    user_password=view_password,
    owner_password=owner_password,
    algorithm="AES-256",
)
with open("contract_encrypted.pdf", "wb") as f:
    writer.write(f)

# Password removal requires authorization and the known password; it is not a bypass.
reader = PdfReader("contract_encrypted.pdf")
if not reader.decrypt(view_password):
    raise ValueError("Incorrect PDF password")
writer = PdfWriter()
writer.append_pages_from_reader(reader)
with open("contract_decrypted.pdf", "wb") as f:
    writer.write(f)
```

Reopen the encrypted output with the intended password and verify its content;
reopen a decrypted output without a password before delivering it. Owner-password
permissions are reader-enforced restrictions, not a substitute for access control.
