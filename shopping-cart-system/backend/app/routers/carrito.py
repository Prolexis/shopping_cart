from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, schemas, models
from ..auth import get_current_user
from ..database import get_db

router = APIRouter(prefix="/carrito", tags=["Carrito"])


@router.get("/", response_model=schemas.CarritoOut)
def ver_carrito(
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user),
):
    return crud.get_carrito(db, current_user.id)


@router.post("/items", response_model=schemas.ItemCarritoOut)
def agregar_item(
    item: schemas.ItemCarritoCreate,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user),
):
    try:
        return crud.add_item_carrito(db, current_user.id, item.producto_id, item.cantidad)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/items/{item_id}", response_model=schemas.ItemCarritoOut)
def actualizar_item(
    item_id: int,
    data: schemas.ItemCarritoUpdate,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user),
):
    item = crud.update_item_carrito(db, item_id, current_user.id, data.cantidad)
    if item is None and data.cantidad > 0:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    return item


@router.delete("/items/{item_id}")
def quitar_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user),
):
    crud.remove_item_carrito(db, item_id, current_user.id)
    return {"message": "Item eliminado del carrito"}


@router.post("/checkout", response_model=schemas.PedidoOut)
def checkout(
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user),
):
    try:
        return crud.checkout(db, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))