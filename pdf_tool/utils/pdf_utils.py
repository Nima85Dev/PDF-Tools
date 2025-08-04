from PyPDF2 import PdfMerger, PdfReader, PdfWriter
import os

def merge_pdfs(pdf_paths, output_path):
    merger = PdfMerger()
    for pdf in pdf_paths:
        merger.append(pdf)
    merger.write(output_path)
    merger.close()

def parse_page_range(range_str):
    pages = set()
    parts = range_str.split(",")
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            try:
                start, end = map(int, part.split("-"))
                if start > end or start < 1:
                    raise ValueError
                pages.update(range(start - 1, end))
            except Exception:
                raise ValueError(f"Invalid range: {part}")
        else:
            try:
                page = int(part)
                if page < 1:
                    raise ValueError
                pages.add(page - 1)
            except Exception:
                raise ValueError(f"Invalid page number: {part}")
    return sorted(pages)

def split_by_combined_ranges(pdf_path, output_dir, range_str):
    reader = PdfReader(pdf_path)
    writer = PdfWriter()
    pages = parse_page_range(range_str)

    for i in pages:
        if i < len(reader.pages):
            writer.add_page(reader.pages[i])

    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    output_path = os.path.join(output_dir, f"{base_name}_combined_pages.pdf")
    with open(output_path, "wb") as f:
        writer.write(f)

def split_ranges_to_files(pdf_path, output_dir, range_str):
    reader = PdfReader(pdf_path)
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]

    ranges = [r.strip() for r in range_str.split(",") if r.strip()]
    for r in ranges:
        writer = PdfWriter()
        pages = parse_page_range(r)
        for i in pages:
            if i < len(reader.pages):
                writer.add_page(reader.pages[i])
        output_path = os.path.join(output_dir, f"{base_name}_pages_{r.replace('-', '_')}.pdf")
        with open(output_path, "wb") as f:
            writer.write(f)

def split_even_odd(pdf_path, output_dir):
    reader = PdfReader(pdf_path)
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]

    even_writer = PdfWriter()
    odd_writer = PdfWriter()

    for i, page in enumerate(reader.pages):
        if (i + 1) % 2 == 0:
            even_writer.add_page(page)
        else:
            odd_writer.add_page(page)

    with open(os.path.join(output_dir, f"{base_name}_even_pages.pdf"), "wb") as f:
        even_writer.write(f)

    with open(os.path.join(output_dir, f"{base_name}_odd_pages.pdf"), "wb") as f:
        odd_writer.write(f)
