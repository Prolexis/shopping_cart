from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/favoritos", tags=["favoritos"])

@router.get("/", response_model=List[schemas.FavoritoResponse])
def read_favoritos(
    current_user=Depends(auth.get_current_comprador),
    db: Session = Depends(get_db)
):
    return crud.get_favoritos_by_usuario(db, current_user.id)

@router.post("/{producto_id}", response_model=schemas.FavoritoInDB)
def add_favorito(
    producto_id: int,
    current_user=Depends(auth.get_current_comprador),
    db: Session = Depends(get_db)
):
    p = crud.get_producto_by_id(db, producto_id)
    if not p:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return crud.add_favorito(db, current_user.id, producto_id)

@router.delete("/{producto_id}")
def remove_favorito(
    producto_id: int,
    current_user=Depends(auth.get_current_comprador),
    db: Session = Depends(get_db)
):
    if not crud.remove_favorito(db, current_user.id, producto_id):
        raise HTTPException(status_code=404, detail="Favorito no encontrado")
    return {"ok": True, "message": "Eliminado de favoritos"}
