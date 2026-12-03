"""Prepend the standalone cover (no HOD line) and the institute certificate
(with the HOD signature block) onto the main report, which otherwise starts
at Company's Certificate. Overwrites the report in place."""
import sys
import pymupdf

cover_path, certificate_path, report_path = sys.argv[1:4]

merged = pymupdf.open()
with pymupdf.open(cover_path) as cover:
    merged.insert_pdf(cover)
with pymupdf.open(certificate_path) as certificate:
    merged.insert_pdf(certificate)
with pymupdf.open(report_path) as report:
    merged.insert_pdf(report)
    meta = report.metadata

merged.set_metadata(meta)
count = merged.page_count
merged.save(report_path, garbage=3, deflate=True)
merged.close()
print(f"Prepended cover + institute certificate -> {report_path} ({count} pages total)")
