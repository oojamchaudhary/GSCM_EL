from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from io import BytesIO

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.supplier import Supplier
from app.models.evaluation import Evaluation

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/suppliers/excel")
def export_suppliers_excel(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    import openpyxl

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Suppliers"
    headers = ["ID", "Name", "Category", "Country", "Risk Level", "Overall Score", "Active", "Certified"]
    ws.append(headers)

    suppliers = db.query(Supplier).all()
    for s in suppliers:
        ws.append([s.id, s.name, s.category, s.country, s.risk_level, s.overall_score, s.is_active, s.is_certified])

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=suppliers_report.xlsx"},
    )


@router.get("/suppliers/pdf")
def export_suppliers_pdf(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Supplier Evaluation Report", styles["Title"]))
    elements.append(Spacer(1, 20))

    data = [["ID", "Name", "Category", "Risk", "Score"]]
    suppliers = db.query(Supplier).filter(Supplier.is_active == True).order_by(Supplier.overall_score.desc()).all()
    for s in suppliers:
        data.append([str(s.id), s.name or "", s.category or "", s.risk_level or "", f"{s.overall_score:.2f}"])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e40af")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
    ]))
    elements.append(table)
    doc.build(elements)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=suppliers_report.pdf"},
    )
