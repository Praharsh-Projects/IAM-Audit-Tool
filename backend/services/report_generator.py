from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas


def _draw_wrapped_text(pdf: canvas.Canvas, text: str, x: int, y: int, width: int, font_size: int = 10) -> int:
    lines = simpleSplit(text, "Helvetica", font_size, width)
    for line in lines:
        pdf.drawString(x, y, line)
        y -= 14
    return y


def generate_access_review_pdf(entries: list[dict]) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    _, height = A4

    y = height - 50
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, "IAM Access Review Report")
    y -= 24

    pdf.setFont("Helvetica", 10)
    for entry in entries:
        line = f"User: {entry['username']} | Status: {entry['status']} | Reviewer: {entry['reviewer']}"
        y = _draw_wrapped_text(pdf, line, 40, y, 520)
        y = _draw_wrapped_text(pdf, f"Notes: {entry['notes']}", 40, y, 520)
        y -= 8
        if y < 80:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)

    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return buffer.getvalue()
