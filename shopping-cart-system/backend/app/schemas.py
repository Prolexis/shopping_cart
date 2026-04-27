from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional, List, Dict, Any


# ── Auth ──────────────────────────────────────────────────
class Token(BaseModel):
    access_token: str
    token_type: str
    rol: str
    nombre: Optional[str] = None


class TokenData(BaseModel):
    email: Optional[str] = None


# ── Usuario ───────────────────────────────────────────────
class UsuarioCreate(BaseModel):
    email: EmailStr
    nombre: Optional[str] = None
    password: str = Field(..., min_length=6)   # sin regex avanzado
    rol: str = "cliente"                        # "cliente" o "admin"


class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = None
    password: Optional[str] = Field(None, min_length=6)


class UsuarioOut(BaseModel):
    id: int
    email: str
    nombre: Optional[str] = None
    rol: str
    fecha_registro: datetime
    model_config = ConfigDict(from_attributes=True)


# ── Producto ──────────────────────────────────────────────
class ProductoCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=255)
    descripcion: Optional[str] = None
    precio: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    categoria: Optional[str] = None
    imagen_url: Optional[str] = "https://placehold.co/400x300/1F4E79/FFFFFF?text=Producto"


class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    precio: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    categoria: Optional[str] = None
    imagen_url: Optional[str] = None
    activo: Optional[bool] = None


class ProductoOut(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str] = None
    precio: float
    stock: int
    categoria: Optional[str] = None
    imagen_url: Optional[str] = None
    activo: bool
    creado_en: datetime
    model_config = ConfigDict(from_attributes=True)


# ── Carrito ───────────────────────────────────────────────
class ItemCarritoCreate(BaseModel):
    producto_id: int
    cantidad: int = Field(..., gt=0)


class ItemCarritoUpdate(BaseModel):
    cantidad: int = Field(..., gt=0)


class ItemCarritoOut(BaseModel):
    id: int
    carrito_id: int
    producto_id: int
    cantidad: int
    precio_unitario: float
    producto: ProductoOut
    model_config = ConfigDict(from_attributes=True)


class CarritoOut(BaseModel):
    id: int
    usuario_id: int
    items: List[ItemCarritoOut] = []
    model_config = ConfigDict(from_attributes=True)


# ── Pedido ────────────────────────────────────────────────
class PedidoItemOut(BaseModel):
    id: int
    pedido_id: int
    producto_id: int
    cantidad: int
    precio_unitario: float
    subtotal: float
    producto: ProductoOut
    model_config = ConfigDict(from_attributes=True)


class PedidoOut(BaseModel):
    id: int
    usuario_id: int
    total: float
    estado: str
    creado_en: datetime
    items: List[PedidoItemOut] = []
    model_config = ConfigDict(from_attributes=True)


class PedidoEstadoUpdate(BaseModel):
    estado: str


# ── Dashboard ─────────────────────────────────────────────
class MetricasOut(BaseModel):
    ventas_hoy: float
    producto_mas_vendido: Optional[str] = None
    ingresos_totales: float
    total_pedidos: int
    total_clientes: int
    total_productos_activos: int


class EvolucionVentaOut(BaseModel):
    dia: str
    total: float


class EstadisticasOut(BaseModel):
    promedio_compra_por_usuario: float
    distribucion_categorias: Dict[str, Any]
    frecuencia_compras: Dict[str, Any]