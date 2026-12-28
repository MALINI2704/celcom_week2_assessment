"""Generate 3 clean, multi-page sample PDFs for Part C testing."""

from pathlib import Path


def _escape_pdf_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_simple_pdf(path: Path, pages: list[list[str]]) -> None:
    """Write a valid multi-page PDF 1.4 file using pure Python."""
    objects: list[bytes] = []

    # Object 1: Catalog, Object 2: Pages (placeholder), Object 3: Font
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(b"")  # placeholder for Pages
    objects.append(
        b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    )

    page_obj_nums: list[int] = []
    next_obj_num = 4

    for lines in pages:
        content_lines = ["BT", "/F1 11 Tf", "50 750 Td", "16 TL"]
        for idx, line in enumerate(lines):
            escaped = _escape_pdf_text(line)
            if idx == 0:
                content_lines.append(f"({escaped}) Tj")
            else:
                content_lines.append(f"T* ({escaped}) Tj")
        content_lines.append("ET")
        stream_bytes = "\n".join(content_lines).encode("latin-1", errors="replace")

        content_num = next_obj_num
        page_num = next_obj_num + 1
        next_obj_num += 2
        page_obj_nums.append(page_num)

        objects.append(
            f"{content_num} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode()
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )
        objects.append(
            f"{page_num} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content_num} 0 R >>\nendobj\n".encode()
        )

    kids = " ".join(f"{n} 0 R" for n in page_obj_nums)
    objects[1] = (
        f"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {len(page_obj_nums)} >>\nendobj\n".encode()
    )

    header = b"%PDF-1.4\n"
    offsets: list[int] = []
    body = bytearray(header)
    for obj in objects:
        offsets.append(len(body))
        body.extend(obj)

    xref_pos = len(body)
    body.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    body.extend(b"0000000000 65535 f \n")
    for off in offsets:
        body.extend(f"{off:010d} 00000 n \n".encode())

    body.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode()
    )
    path.write_bytes(bytes(body))


if __name__ == "__main__":
    docs_dir = Path(__file__).parent / "sample_docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    write_simple_pdf(
        docs_dir / "leave_policy.pdf",
        pages=[
            [
                "NovaTech HR Leave Policy (2025 Edition)",
                "1. Annual Earned Leave: Full-time employees receive 20 days of paid annual leave per year.",
                "Up to 5 unused annual leave days may be carried forward to the next calendar year.",
                "2. Sick Leave: Employees are entitled to 10 paid sick leave days annually.",
                "A medical certificate is required if sick leave exceeds 3 consecutive working days.",
            ],
            [
                "NovaTech HR Leave Policy - Page 2",
                "3. Parental Leave: Primary caregivers receive 26 weeks of paid parental leave.",
                "Secondary caregivers receive 4 weeks of paid paternity or partner leave.",
                "4. Leave Approval: Requests for 3 or more days must be submitted at least 7 days in advance",
                "through the HR portal and approved by the reporting manager.",
            ],
        ],
    )

    write_simple_pdf(
        docs_dir / "remote_work_policy.pdf",
        pages=[
            [
                "NovaTech Remote and Hybrid Work Guide",
                "1. Hybrid Schedule: Core engineering and product teams work from the office 3 days a week",
                "(Tuesday, Wednesday, and Thursday) and may work remotely on Monday and Friday.",
                "2. Core Collaboration Hours: All remote and hybrid staff must be reachable on Slack",
                "between 10:30 AM and 4:00 PM IST.",
            ],
            [
                "NovaTech Remote and Hybrid Work Guide - Page 2",
                "3. Home Office Stipend: New employees receive a one-time stipend of INR 25,000",
                "to purchase an ergonomic chair, desk, or external monitor.",
                "4. Monthly Internet Allowance: Employees may claim up to INR 1,500 per month",
                "for home broadband by uploading the monthly invoice in the finance portal.",
            ],
        ],
    )

    write_simple_pdf(
        docs_dir / "it_security_policy.pdf",
        pages=[
            [
                "NovaTech IT Security Handbook",
                "1. Password Standard: Passwords must be at least 14 characters long and include",
                "uppercase letters, lowercase letters, numbers, and special symbols.",
                "2. Multi-Factor Authentication (MFA): MFA is mandatory for email, GitHub, and cloud dashboards.",
                "3. Laptop Encryption: All company laptops must have full-disk encryption enabled at all times.",
            ],
            [
                "NovaTech IT Security Handbook - Page 2",
                "4. Incident Reporting: Lost laptops or suspected phishing emails must be reported",
                "to security@novatech.example within 1 hour of discovery.",
                "5. Public Wi-Fi: Employees must connect to the company VPN whenever using public Wi-Fi.",
            ],
        ],
    )
    print("Generated 3 sample PDFs in", docs_dir)
