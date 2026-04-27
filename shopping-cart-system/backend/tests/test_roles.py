import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_roles.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def get_token(email, password, rol="comprador"):
    client.post("/auth/registro", json={
        "email": email, "password": password, "nombre": "Test", "rol": rol
    })
    resp = client.post("/auth/login", data={"username": email, "password": password})
    return resp.json()["access_token"]

def test_vendedor_can_create_product():
    token = get_token("vendedor@test.com", "Password123!", "vendedor")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.post("/productos/", headers=headers, json={
        "nombre": "Producto Test",
        "descripcion": "Desc",
        "precio": 100.0,
        "stock": 10,
        "categoria": "Otros"
    })
    assert response.status_code == 201
    assert response.json()["nombre"] == "Producto Test"

def test_comprador_cannot_create_product():
    token = get_token("comprador@test.com", "Password123!", "comprador")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.post("/productos/", headers=headers, json={
        "nombre": "Producto Test",
        "descripcion": "Desc",
        "precio": 100.0,
        "stock": 10,
        "categoria": "Otros"
    })
    # Debe fallar porque el comprador no tiene permisos de vendedor
    assert response.status_code == 403
