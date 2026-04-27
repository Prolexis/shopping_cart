from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, schemas, models
from ..auth import get_current_user, require_admin
from ..database import get_db

router = APIRouter(prefix="/productos", tags=["Productos"])


@router.get("/", response_model=List[schemas.ProductoOut])
def listar_productos(
    skip: int = 0,
    limit: int = 100,
    categoria: Optional[str] = Query(None),
    buscar: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    return crud.get_productos(db, skip=skip, limit=limit, categoria=categoria, buscar=buscar)


@router.get("/categorias", response_model=List[str])
def listar_categorias(db: Session = Depends(get_db)):
    return crud.get_categorias(db)


@router.get("/{producto_id}", response_model=schemas.ProductoOut)
def obtener_producto(producto_id: int, db: Session = Depends(get_db)):
    p = crud.get_producto_by_id(db, producto_id)
    if not p or not p.activo:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return p


@router.post("/", response_model=schemas.ProductoOut)
def crear_producto(
    producto: schemas.ProductoCreate,
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    return crud.create_producto(db, producto)


@router.put("/{producto_id}", response_model=schemas.ProductoOut)
def actualizar_producto(
    producto_id: int,
    data: schemas.ProductoUpdate,
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    p = crud.update_producto(db, producto_id, data)
    if not p:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return p


@router.delete("/{producto_id}")
def eliminar_producto(
    producto_id: int,
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    ok = crud.delete_producto(db, producto_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"message": "Producto desactivado correctamente"}