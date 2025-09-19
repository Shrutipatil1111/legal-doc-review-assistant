import json
import csv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def save_json(clauses, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump([clause.dict() for clause in clauses], f, indent=2)

def save_csv(clauses, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Index", "Type", "Text", "Location", "Confidence", "Compliance"])
        for cl in clauses:
            writer.writerow([
                cl.clause_index,
                cl.clause_type,
                cl.clause_text,
                cl.source_location,
                cl.confidence_score,
                json.dumps(cl.compliance)
            ])

def save_pdf(clauses, path):
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    y = height - 50
    c.setFont("Helvetica", 10)
    c.drawString(50, y, "Clause Summary Report")
    y -= 30

    for cl in clauses:
        block = f"[{cl.clause_index}] {cl.clause_type.upper()}:\n{cl.clause_text}\nCompliance: {json.dumps(cl.compliance)}"
        for line in block.split("\n"):
            if y < 50:
                c.showPage()
                y = height - 50
                c.setFont("Helvetica", 10)
            c.drawString(50, y, line)
            y -= 15

        y -= 10

    c.save()
