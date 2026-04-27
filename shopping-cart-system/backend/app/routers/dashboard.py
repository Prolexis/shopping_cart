from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from .. import crud, models
from ..auth import require_admin
from ..database import get_db

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/metricas")
def metricas(
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    return crud.get_metricas(db)


@router.get("/ventas/evolucion")
def ventas_evolucion(
    dias: int = Query(30),
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    return crud.get_ventas_evolucion(db, dias)


@router.get("/estadisticas")
def estadisticas(
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    return crud.get_estadisticas(db)