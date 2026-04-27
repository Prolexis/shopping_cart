import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_client_side_session, create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

# Configuración de base de datos de prueba
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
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

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Bienvenido al sistema de carrito de compras"}

def test_register_user():
    response = client.post(
        "/auth/registro",
        json={
            "email": "test@example.com",
            "password": "Password123!",
            "nombre": "Test User",
            "rol": "comprador"
        }
    )
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"

def test_login_user():
    # Registrar primero
    client.post(
        "/auth/registro",
        json={
            "email": "test@example.com",
            "password": "Password123!",
            "nombre": "Test User",
            "rol": "comprador"
        }
    )
    # Login
    response = client.post(
        "/auth/login",
        data={"username": "test@example.com", "password": "Password123!"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
