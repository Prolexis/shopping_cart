from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    DateTime, ForeignKey, Text, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    nombre = Column(String(100))
    rol = Column(String(20), default="cliente")   # "cliente" o "admin"
    fecha_registro = Column(DateTime(timezone=True), server_default=func.now())

    carritos = relationship("Carrito", back_populates="usuario", cascade="all, delete-orphan")
    pedidos  = relationship("Pedido",  back_populates="usuario", cascade="all, delete-orphan")


class Producto(Base):
    __tablename__ = "productos"
    id = Column(Integer, primary_key=True, index=True)
    nombre      = Column(String(255), nullable=False)
    descripcion = Column(Text)
    precio      = Column(Float, nullable=False)
    stock       = Column(Integer, nullable=False)
    categoria   = Column(String(100))
    imagen_url  = Column(String(500),
                         default="https://placehold.co/400x300/1F4E79/FFFFFF?text=Producto")
    activo      = Column(Boolean, default=True)
    creado_en   = Column(DateTime(timezone=True), server_default=func.now())

    carrito_items = relationship("CarritoItem", back_populates="producto")
    pedido_items  = relationship("PedidoItem",  back_populates="producto")


class Carrito(Base):
    __tablename__ = "carritos"
    id         = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    creado_en  = Column(DateTime(timezone=True), server_default=func.now())

    usuario = relationship("Usuario", back_populates="carritos")
    items   = relationship("CarritoItem", back_populates="carrito", cascade="all, delete-orphan")


class CarritoItem(Base):
    __tablename__ = "carrito_items"
    id             = Column(Integer, primary_key=True, index=True)
    carrito_id     = Column(Integer, ForeignKey("carritos.id",   ondelete="CASCADE"), nullable=False)
    producto_id    = Column(Integer, ForeignKey("productos.id",  ondelete="CASCADE"), nullable=False)
    cantidad       = Column(Integer, nullable=False)
    precio_unitario = Column(Float, nullable=False)   # precio congelado al agregar

    carrito  = relationship("Carrito",  back_populates="items")
    producto = relationship("Producto", back_populates="carrito_items")


class Pedido(Base):
    __tablename__ = "pedidos"
    id         = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    total      = Column(Float, nullable=False)
    estado     = Column(String(20), default="completado")
    creado_en  = Column(DateTime(timezone=True), server_default=func.now())

    usuario = relationship("Usuario", back_populates="pedidos")
    items   = relationship("PedidoItem", back_populates="pedido", cascade="all, delete-orphan")


class PedidoItem(Base):
    __tablename__ = "pedido_items"
    id              = Column(Integer, primary_key=True, index=True)
    pedido_id       = Column(Integer, ForeignKey("pedidos.id",  ondelete="CASCADE"), nullable=False)
    producto_id     = Column(Integer, ForeignKey("productos.id", ondelete="CASCADE"), nullable=False)
    cantidad        = Column(Integer, nullable=False)
    precio_unitario = Column(Float,   nullable=False)
    subtotal        = Column(Float,   nullable=False)

    pedido   = relationship("Pedido",   back_populates="items")
    producto = relationship("Producto", back_populates="pedido_items")


# Índices de rendimiento
Index("ix_pedidos_usuario_fecha",  Pedido.usuario_id,  Pedido.creado_en)
Index("ix_productos_categoria",    Producto.categoria)