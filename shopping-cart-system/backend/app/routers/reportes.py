from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import date
from .. import models
from ..auth import require_admin
from ..database import get_db
from ..utils.report_generator import generar_reporte_operacional, generar_reporte_gestion

router = APIRouter(prefix="/reportes", tags=["Reportes"])


@router.get("/operacional")
def reporte_operacional(
    fecha_inicio: date = Query(...),
    fecha_fin: date = Query(...),
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    pdf = generar_reporte_operacional(db, fecha_inicio, fecha_fin)
    return StreamingResponse(
        iter([pdf]),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=reporte_operacional.pdf"},
    )


@router.get("/gestion")
def reporte_gestion(
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    pdf = generar_reporte_gestion(db)
    return StreamingResponse(
        iter([pdf]),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=reporte_gestion.pdf"},
    )