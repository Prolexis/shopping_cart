from sqlalchemy.orm import Session
from sqlalchemy import func, desc, extract
from datetime import date, timedelta
from typing import Optional
from . import models, schemas


# ── Usuario ───────────────────────────────────────────────
def get_user_by_email(db: Session, email: str):
    return db.query(models.Usuario).filter(models.Usuario.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.Usuario).filter(models.Usuario.id == user_id).first()

def create_user(db: Session, user: schemas.UsuarioCreate, hashed_password: str):
    db_user = models.Usuario(
        email=user.email,
        password_hash=hashed_password,
        nombre=user.nombre,
        rol=user.rol,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    # Crear carrito vacío automáticamente
    carrito = models.Carrito(usuario_id=db_user.id)
    db.add(carrito)
    db.commit()
    return db_user


# ── Producto ──────────────────────────────────────────────
def get_productos(db: Session, skip: int = 0, limit: int = 100,
                  categoria: str = None, buscar: str = None):
    q = db.query(models.Producto).filter(models.Producto.activo == True)
    if categoria:
        q = q.filter(models.Producto.categoria == categoria)
    if buscar:
        q = q.filter(
            models.Producto.nombre.ilike(f"%{buscar}%") |
            models.Producto.descripcion.ilike(f"%{buscar}%")
        )
    return q.offset(skip).limit(limit).all()

def get_producto_by_id(db: Session, producto_id: int):
    return db.query(models.Producto).filter(models.Producto.id == producto_id).first()

def get_categorias(db: Session):
    rows = db.query(models.Producto.categoria).filter(
        models.Producto.activo == True,
        models.Producto.categoria != None
    ).distinct().all()
    return [r[0] for r in rows]

def create_producto(db: Session, producto: schemas.ProductoCreate):
    db_p = models.Producto(**producto.model_dump())
    db.add(db_p)
    db.commit()
    db.refresh(db_p)
    return db_p

def update_producto(db: Session, producto_id: int, data: schemas.ProductoUpdate):
    db_p = get_producto_by_id(db, producto_id)
    if not db_p:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(db_p, field, value)
    db.commit()
    db.refresh(db_p)
    return db_p

def delete_producto(db: Session, producto_id: int):
    db_p = get_producto_by_id(db, producto_id)
    if not db_p:
        return False
    db_p.activo = False
    db.commit()
    return True


# ── Carrito ───────────────────────────────────────────────
def get_carrito(db: Session, usuario_id: int):
    carrito = db.query(models.Carrito).filter(
        models.Carrito.usuario_id == usuario_id
    ).first()
    if not carrito:
        carrito = models.Carrito(usuario_id=usuario_id)
        db.add(carrito)
        db.commit()
        db.refresh(carrito)
    return carrito

def add_item_carrito(db: Session, usuario_id: int, producto_id: int, cantidad: int):
    carrito = get_carrito(db, usuario_id)
    producto = get_producto_by_id(db, producto_id)
    if not producto or not producto.activo:
        raise ValueError("Producto no disponible")
    if producto.stock < cantidad:
        raise ValueError(f"Stock insuficiente. Disponible: {producto.stock}")

    item = db.query(models.CarritoItem).filter(
        models.CarritoItem.carrito_id == carrito.id,
        models.CarritoItem.producto_id == producto_id,
    ).first()

    if item:
        nueva = item.cantidad + cantidad
        if producto.stock < nueva:
            raise ValueError(f"Stock insuficiente. Disponible: {producto.stock}")
        item.cantidad = nueva
        item.precio_unitario = producto.precio
    else:
        item = models.CarritoItem(
            carrito_id=carrito.id,
            producto_id=producto_id,
            cantidad=cantidad,
            precio_unitario=producto.precio,
        )
        db.add(item)
    db.commit()
    db.refresh(item)
    return item

def update_item_carrito(db: Session, item_id: int, usuario_id: int, cantidad: int):
    carrito = get_carrito(db, usuario_id)
    item = db.query(models.CarritoItem).filter(
        models.CarritoItem.id == item_id,
        models.CarritoItem.carrito_id == carrito.id,
    ).first()
    if not item:
        return None
    if cantidad <= 0:
        db.delete(item)
        db.commit()
        return None
    item.cantidad = cantidad
    db.commit()
    db.refresh(item)
    return item

def remove_item_carrito(db: Session, item_id: int, usuario_id: int):
    carrito = get_carrito(db, usuario_id)
    item = db.query(models.CarritoItem).filter(
        models.CarritoItem.id == item_id,
        models.CarritoItem.carrito_id == carrito.id,
    ).first()
    if item:
        db.delete(item)
        db.commit()
        return True
    return False

def checkout(db: Session, usuario_id: int):
    carrito = get_carrito(db, usuario_id)
    if not carrito.items:
        raise ValueError("El carrito está vacío")

    total = 0.0
    for item in carrito.items:
        prod = get_producto_by_id(db, item.producto_id)
        if not prod:
            raise ValueError(f"Producto ID {item.producto_id} no encontrado")
        if prod.stock < item.cantidad:
            raise ValueError(f"Stock insuficiente para '{prod.nombre}'")
        total += item.cantidad * item.precio_unitario

    pedido = models.Pedido(usuario_id=usuario_id, total=round(total, 2))
    db.add(pedido)
    db.flush()

    for item in carrito.items:
        prod = get_producto_by_id(db, item.producto_id)
        db.add(models.PedidoItem(
            pedido_id=pedido.id,
            producto_id=item.producto_id,
            cantidad=item.cantidad,
            precio_unitario=item.precio_unitario,
            subtotal=round(item.cantidad * item.precio_unitario, 2),
        ))
        prod.stock -= item.cantidad
        db.delete(item)

    db.commit()
    db.refresh(pedido)
    return pedido


# ── Pedidos ───────────────────────────────────────────────
def get_pedidos(db: Session, usuario_id: int = None):
    q = db.query(models.Pedido)
    if usuario_id:
        q = q.filter(models.Pedido.usuario_id == usuario_id)
    return q.order_by(desc(models.Pedido.creado_en)).all()

def get_pedido_by_id(db: Session, pedido_id: int):
    return db.query(models.Pedido).filter(models.Pedido.id == pedido_id).first()

def update_estado_pedido(db: Session, pedido_id: int, estado: str):
    pedido = get_pedido_by_id(db, pedido_id)
    if not pedido:
        return None
    pedido.estado = estado
    db.commit()
    db.refresh(pedido)
    return pedido


# ── Dashboard ─────────────────────────────────────────────
def get_metricas(db: Session):
    from sqlalchemy import Date as SADate
    hoy = date.today()

    ventas_hoy = db.query(
        func.coalesce(func.sum(models.Pedido.total), 0)
    ).filter(
        func.cast(models.Pedido.creado_en, SADate) == hoy
    ).scalar()

    ingresos_totales = db.query(
        func.coalesce(func.sum(models.Pedido.total), 0)
    ).scalar()

    total_pedidos = db.query(func.count(models.Pedido.id)).scalar()

    total_clientes = db.query(func.count(models.Usuario.id)).filter(
        models.Usuario.rol == "cliente"
    ).scalar()

    total_productos_activos = db.query(func.count(models.Producto.id)).filter(
        models.Producto.activo == True
    ).scalar()

    top = (
        db.query(
            models.Producto.nombre,
            func.sum(models.PedidoItem.cantidad).label("total")
        )
        .join(models.PedidoItem, models.PedidoItem.producto_id == models.Producto.id)
        .group_by(models.Producto.nombre)
        .order_by(desc(func.sum(models.PedidoItem.cantidad)))
        .first()
    )

    return {
        "ventas_hoy": float(ventas_hoy),
        "ingresos_totales": float(ingresos_totales),
        "producto_mas_vendido": top[0] if top else None,
        "total_pedidos": total_pedidos,
        "total_clientes": total_clientes,
        "total_productos_activos": total_productos_activos,
    }

def get_ventas_evolucion(db: Session, dias: int = 30):
    fecha_inicio = date.today() - timedelta(days=dias)
    result = db.execute(
        __import__("sqlalchemy").text(
            "SELECT DATE(creado_en) as dia, SUM(total) as total "
            "FROM pedidos "
            "WHERE creado_en >= :fecha "
            "GROUP BY DATE(creado_en) "
            "ORDER BY dia"
        ),
        {"fecha": str(fecha_inicio)}
    )
    return [{"dia": str(r.dia), "total": float(r.total)} for r in result]

def get_estadisticas(db: Session):
    ingresos = float(
        db.query(func.coalesce(func.sum(models.Pedido.total), 0)).scalar()
    )
    clientes = db.query(func.count(models.Usuario.id)).filter(
        models.Usuario.rol == "cliente"
    ).scalar()
    promedio = ingresos / clientes if clientes else 0.0

    # Distribución por categoría como dict
    cats = (
        db.query(
            models.Producto.categoria,
            func.sum(models.PedidoItem.cantidad).label("qty")
        )
        .join(models.PedidoItem, models.PedidoItem.producto_id == models.Producto.id)
        .group_by(models.Producto.categoria)
        .all()
    )
    distribucion = {c: int(q) for c, q in cats if c}

    # Frecuencia de compras por día de semana como dict
    dias_nombres = ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"]
    freq_rows = (
        db.query(
            extract("dow", models.Pedido.creado_en).label("dia"),
            func.count(models.Pedido.id).label("pedidos")
        )
        .group_by("dia")
        .order_by("dia")
        .all()
    )
    frecuencia = {dias_nombres[int(d)]: int(p) for d, p in freq_rows}

    return {
        "promedio_compra_por_usuario": promedio,
        "distribucion_categorias": distribucion,
        "frecuencia_compras": frecuencia,
    }