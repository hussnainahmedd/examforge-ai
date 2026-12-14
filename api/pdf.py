"""Generate a complete ExamForge AI exam paper as a PDF.

Self-contained Vercel function: it builds a valid multi-page PDF using
only Python's standard library, so no PDF package is required.
"""

import json
import textwrap
from http.server import BaseHTTPRequestHandler


def pdf_escape(text):
    return (
        str(text)
        .replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
        .encode("latin-1", "replace")
        .decode("latin-1")
    )


def build_pdf(paper):
    questions = paper.get("questions", [])[:80]
    total = paper.get("total_marks", sum(q.get("marks", 0) for q in questions))
    target = paper.get("target_marks", total)
    topics = paper.get("topics_covered", len({q.get("topic") for q in questions}))
    score = paper.get("score", 0)

    # Each page is a list of PDF drawing commands. A4 = 595 x 842 points.
    pages = []
    ops = []
    y = 842

    def new_page(first=False):
        nonlocal ops, y
        if ops:
            pages.append(ops)
        ops = []
        y = 842
        # Premium green header with gold accent
        ops.append("0.012 0.184 0.129 rg 0 772 595 70 re f")
        ops.append("0.04 0.66 0.40 rg 0 772 595 5 re f")
        ops.append("1 0.88 0.54 rg 48 777 42 3 re f")
        ops.append("1 1 1 rg BT /F2 23 Tf 48 814 Td (ExamForge AI) Tj ET")
        ops.append(
            "0.78 0.93 0.85 rg BT /F1 9.5 Tf 48 795 Td "
            "(CS344L  |  TOPIC 14  |  GENETIC ALGORITHMS  |  WEEK 8) Tj ET"
        )
        ops.append("1 1 1 rg BT /F2 10 Tf 430 814 Td (AIR UNIVERSITY) Tj ET")
        ops.append("0.78 0.93 0.85 rg BT /F1 9.5 Tf 458 795 Td (ISLAMABAD) Tj ET")
        y = 738
        if first:
            text("Generated Exam Paper", 48, y, 27, bold=True)
            y -= 22
            text("Hussnain Ahmad  |  242816  |  BSCS V-C", 48, y, 11, bold=True, color=(0.03, 0.48, 0.29))
            y -= 28
            # Summary cards
            cards = [
                ("TOTAL MARKS", f"{total} / {target}"),
                ("TOPICS", f"{topics} / 10"),
                ("QUESTIONS", str(len(questions))),
                ("FITNESS", f"{float(score):.2f}"),
            ]
            card_w = 118
            for i, (label, value) in enumerate(cards):
                x = 48 + i * (card_w + 9)
                ops.append(f"0.95 0.98 0.96 rg {x} {y-48} {card_w} 58 re f")
                ops.append(f"0.04 0.66 0.40 rg {x} {y+7} {card_w} 3 re f")
                text(label, x + 12, y - 8, 8, bold=True, color=(0.40, 0.47, 0.44))
                text(value, x + 12, y - 32, 18, bold=True)
            y -= 78
            text("Instructions", 48, y, 13, bold=True)
            y -= 17
            for instruction in [
                "Attempt all questions.",
                "Marks are written with every question.",
                "Write clear answers with examples where required.",
            ]:
                text("-  " + instruction, 58, y, 10.5, color=(0.25, 0.34, 0.30))
                y -= 15
            y -= 14

    def text(value, x, yy, size=11, bold=False, color=(0.06, 0.14, 0.11)):
        font = "F2" if bold else "F1"
        ops.append(
            f"{color[0]} {color[1]} {color[2]} rg BT /{font} {size} Tf "
            f"{x} {yy} Td ({pdf_escape(value)}) Tj ET"
        )

    def right_text(value, yy, size=11, bold=True):
        width = len(str(value)) * size * 0.58
        text(value, 547 - width, yy, size, bold=bold)

    def line(x1, yy, x2):
        ops.append(f"0.82 0.89 0.85 RG 1 w {x1} {yy} m {x2} {yy} l S")

    new_page(first=True)

    for number, question in enumerate(questions, start=1):
        wrapped = textwrap.wrap(str(question.get("question", "")), width=78) or [""]
        needed = 58 + len(wrapped) * 15
        if y - needed < 72:
            new_page()

        card_top = y + 16
        card_height = 42 + len(wrapped) * 15
        ops.append(f"0.985 0.995 0.99 rg 42 {card_top-card_height} 511 {card_height} re f")
        ops.append(f"0.04 0.66 0.40 rg 42 {card_top-card_height} 5 {card_height} re f")
        ops.append(f"0.88 0.93 0.90 RG 0.7 w 42 {card_top-card_height} 511 {card_height} re S")
        text(f"Q{number}", 58, y, 12, bold=True, color=(0.03, 0.48, 0.29))
        marks_label = f"{question.get('marks', 0)} marks"
        pill_w = 58
        ops.append(f"0.90 0.97 0.93 rg {547-pill_w} {y-4} {pill_w} 20 re f")
        text(marks_label, 547-pill_w+9, y+2, 9.5, bold=True, color=(0.02, 0.35, 0.21))
        first = True
        for part in wrapped:
            text(part, 96, y, 11.5, bold=first)
            y -= 15
            first = False
        meta = (
            f"{question.get('topic', '')}  |  Week {question.get('week', '')}  |  "
            f"{question.get('difficulty', '')}"
        )
        text(meta, 96, y, 9.5, color=(0.40, 0.47, 0.44))
        y -= 24

    if y < 120:
        new_page()
    y -= 4
    text("Paper Summary", 48, y, 14, bold=True)
    y -= 19
    difficulty = paper.get("difficulty_percent", {})
    summary_lines = [
        f"Questions selected: {len(questions)}",
        f"Total marks: {total} / {target}",
        f"Topics covered: {topics} / 10",
        "Difficulty mix: "
        f"Easy {difficulty.get('Easy', 0)}%, "
        f"Medium {difficulty.get('Medium', 0)}%, "
        f"Hard {difficulty.get('Hard', 0)}%",
        f"Genetic Algorithm fitness score: {float(score):.2f}",
    ]
    for item in summary_lines:
        text("-  " + item, 58, y, 10.5)
        y -= 16

    pages.append(ops)

    # Add page footers after pagination is known.
    total_pages = len(pages)
    for index, page_ops in enumerate(pages, start=1):
        footer = (
            f"Hussnain Ahmad (242816) | BSCS V-C | ExamForge AI    "
            f"Page {index} of {total_pages}"
        )
        page_ops.append("0.82 0.89 0.85 RG 1 w 48 48 m 547 48 l S")
        page_ops.append(
            "0.40 0.47 0.44 rg BT /F1 8.5 Tf 48 34 Td "
            f"({pdf_escape(footer)}) Tj ET"
        )

    objects = []

    def add_object(body):
        if isinstance(body, str):
            body = body.encode("latin-1")
        objects.append(body)
        return len(objects)

    font_regular = add_object("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font_bold = add_object("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    page_ids = []
    for page_ops in pages:
        stream = "\n".join(page_ops).encode("latin-1")
        content_id = add_object(
            b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"
        )
        page_id = add_object(
            "<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 {font_regular} 0 R /F2 {font_bold} 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        )
        page_ids.append(page_id)

    pages_id = add_object(
        "<< /Type /Pages /Kids ["
        + " ".join(f"{page_id} 0 R" for page_id in page_ids)
        + f"] /Count {len(page_ids)} >>"
    )
    catalog_id = add_object(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")

    # Fill the Pages parent reference now that its object number is known.
    objects = [
        body.replace(b"{pages}", str(pages_id).encode()) if isinstance(body, bytes) else body
        for body in objects
    ]

    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, body in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{number} 0 obj\n".encode())
        output.extend(body)
        output.extend(b"\nendobj\n")

    xref = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode())
    output.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
        f"startxref\n{xref}\n%%EOF".encode()
    )
    return bytes(output)


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length) if length else b"{}"
            paper = json.loads(raw.decode("utf-8") or "{}")
            pdf = build_pdf(paper)
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header(
                "Content-Disposition", 'attachment; filename="ExamForge-AI-Paper.pdf"'
            )
            self.send_header("Content-Length", str(len(pdf)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(pdf)
        except Exception as error:
            body = json.dumps({"error": str(error)}).encode("utf-8")
            self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
