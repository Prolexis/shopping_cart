from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, models
from ..auth import get_current_user, require_admin
from ..database import get_db

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@router.get("/", response_model=List[schemas.PedidoOut])
def listar_pedidos(
    db: Session = Depends(get_db),
    current_user: models.Usuario = Depends(get_current_user),
):
    if current_user.rol == "admin":
        return crud.get_pedidos(db)
    return crud.get_pedidos(db, usuario_id=current_user.id)


@router.put("/{pedido_id}", response_model=schemas.PedidoOut)
def actualizar_estado(
    pedido_id: int,
    data: schemas.PedidoEstadoUpdate,
    db: Session = Depends(get_db),
    _: models.Usuario = Depends(require_admin),
):
    estados_validos = ["pendiente", "confirmado", "enviado", "entregado", "cancelado", "completado"]
    if data.estado not in estados_validos:
        raise HTTPException(status_code=400, detail="Estado no válido")
    pedido = crud.update_estado_pedido(db, pedido_id, data.estado)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return pedido