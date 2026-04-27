from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, productos, carrito, pedidos, dashboard, reportes
from .database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Shopping Cart API",
    version="2.0.0",
    description="Sistema de Carrito de Compras - FastAPI + PostgreSQL",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(productos.router)
app.include_router(carrito.router)
app.include_router(pedidos.router)
app.include_router(dashboard.router)
app.include_router(reportes.router)

@app.get("/")
def root():
    return {"message": "Shopping Cart API v2.0 - OK"}

@app.get("/health")
def health():
    return {"status": "ok"}