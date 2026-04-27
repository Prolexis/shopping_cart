# 🛒 Sistema Web — Carrito de Compras
### FastAPI + Angular + Streamlit + PostgreSQL + Docker

---

## 🔐 TUS CREDENCIALES CONFIGURADAS

| Campo | Valor |
|---|---|
| Usuario PostgreSQL | `osafael` |
| Contraseña PostgreSQL | `osafael456` |
| Base de datos | `shopping_cart` |
| Puerto PostgreSQL | `5432` |

> ✅ **NO necesitas abrir PostgreSQL manualmente.**
> Docker crea la base de datos automáticamente con estas credenciales.

---

## ⚡ INICIO RÁPIDO (2 pasos)

### Paso 1 — Instalar Docker Desktop
👉 https://www.docker.com/products/docker-desktop
Descarga, instala y asegúrate de que esté corriendo (ícono en la barra del sistema).

### Paso 2 — Ejecutar todo
```bash
# Entra a la carpeta del proyecto
cd shopping-cart-system

# Construye e inicia todos los servicios
docker compose up --build
```

La primera vez tarda ~5 minutos (descarga imágenes, compila Angular).

---

## 🌐 URLs del sistema

| Servicio | URL | Descripción |
|---|---|---|
| 🅰️ **Angular** | http://localhost | Tienda (carrito, productos, pedidos) |
| 📊 **Streamlit** | http://localhost:8501 | Dashboard con métricas y gráficos |
| 📖 **API Docs** | http://localhost:8000/docs | Swagger — prueba todos los endpoints |
| 🔌 **API REST** | http://localhost:8000 | Backend FastAPI |

---

## 👤 Crear tu primer usuario ADMIN

1. Abre http://localhost:8000/docs
2. Busca `POST /auth/registro`
3. Clic en **"Try it out"**
4. Pega este JSON:

```json
{
  "email": "admin@tienda.com",
  "password": "Admin1234",
  "nombre": "Administrador",
  "rol": "admin"
}
```

5. Clic en **Execute**
6. Ahora inicia sesión en http://localhost con ese email y contraseña

---

## 📁 Estructura completa del proyecto

```
shopping-cart-system/
│
├── 📂 backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          ← Punto entrada FastAPI + CORS
│   │   ├── config.py        ← Variables de entorno
│   │   ├── database.py      ← Conexión SQLAlchemy + PostgreSQL
│   │   ├── models.py        ← Tablas: Usuario, Producto, Carrito, Pedido
│   │   ├── schemas.py       ← Validación Pydantic (request/response)
│   │   ├── auth.py          ← JWT + bcrypt
│   │   ├── crud.py          ← Lógica de negocio y consultas BD
│   │   ├── routers/
│   │   │   ├── auth.py      ← POST /auth/registro, /auth/login, /auth/me
│   │   │   ├── productos.py ← GET/POST/PUT/DELETE /productos
│   │   │   ├── carrito.py   ← GET/POST/PUT/DELETE /carrito/items, /checkout
│   │   │   ├── pedidos.py   ← GET /pedidos (historial)
│   │   │   ├── dashboard.py ← GET /dashboard/metricas, /ventas, /estadisticas
│   │   │   └── reportes.py  ← GET /reportes/operacional, /gestion → PDF
│   │   └── utils/
│   │       └── report_generator.py ← Genera PDFs con ReportLab
│   ├── .env                 ← Credenciales (ya configuradas con osafael456)
│   ├── requirements.txt     ← Dependencias Python
│   └── Dockerfile
│
├── 📂 frontend-angular/
│   ├── src/
│   │   ├── index.html       ← Bootstrap 5 CDN
│   │   ├── main.ts
│   │   └── app/
│   │       ├── app.module.ts          ← Módulo raíz
│   │       ├── app-routing.module.ts  ← Rutas con lazy loading
│   │       ├── app.component.*        ← Navbar principal
│   │       ├── guards/
│   │       │   └── auth.guard.ts      ← AuthGuard + AdminGuard
│   │       ├── interceptors/
│   │       │   └── auth.interceptor.ts ← Inyecta JWT en cada request
│   │       ├── services/
│   │       │   ├── auth.service.ts    ← Login, logout, JWT storage
│   │       │   ├── cart.service.ts    ← Operaciones del carrito
│   │       │   └── producto.service.ts ← CRUD productos
│   │       └── modules/
│   │           ├── auth/
│   │           │   ├── login/         ← Formulario de inicio de sesión
│   │           │   └── register/      ← Formulario de registro
│   │           ├── productos/
│   │           │   ├── lista/         ← Catálogo con filtros y búsqueda
│   │           │   └── form/          ← Crear / editar producto (admin)
│   │           ├── carrito/           ← Vista del carrito + checkout
│   │           ├── pedidos/
│   │           │   └── lista/         ← Historial expandible de pedidos
│   │           └── reportes/          ← Descarga de PDFs (solo admin)
│   ├── angular.json
│   ├── package.json
│   ├── tsconfig.json
│   ├── nginx.conf           ← Sirve Angular + proxy al backend
│   └── Dockerfile           ← Build multi-stage: Node → nginx
│
├── 📂 frontend-streamlit/
│   ├── app.py               ← Dashboard completo con Plotly
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker-compose.yml       ← Orquesta los 4 servicios
└── README.md
```

---

## 🔌 Endpoints de la API

| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| POST | /auth/registro | Público | Crear usuario |
| POST | /auth/login | Público | Login → JWT |
| GET | /auth/me | Auth | Ver mi perfil |
| GET | /productos/ | Público | Listar productos |
| POST | /productos/ | Admin | Crear producto |
| PUT | /productos/{id} | Admin | Editar producto |
| DELETE | /productos/{id} | Admin | Desactivar producto |
| GET | /carrito/ | Auth | Ver mi carrito |
| POST | /carrito/items | Auth | Agregar producto |
| PUT | /carrito/items/{id} | Auth | Cambiar cantidad |
| DELETE | /carrito/items/{id} | Auth | Quitar producto |
| POST | /carrito/checkout | Auth | Confirmar compra |
| GET | /pedidos/ | Auth | Mis pedidos (admin ve todos) |
| GET | /dashboard/metricas | Auth | Ventas, ingresos, producto top |
| GET | /dashboard/ventas/evolucion | Auth | Ventas últimos 30 días |
| GET | /dashboard/estadisticas | Auth | Promedios, categorías, frecuencia |
| GET | /reportes/operacional | Admin | PDF de pedidos por fechas |
| GET | /reportes/gestion | Admin | PDF de KPIs |

---

## 🐳 Comandos Docker útiles

```bash
# Iniciar todo (primera vez o tras cambios)
docker compose up --build

# Iniciar en segundo plano
docker compose up -d

# Ver estado de los servicios
docker compose ps

# Ver logs del backend en tiempo real
docker compose logs -f backend

# Ver logs de Angular
docker compose logs -f angular

# Reiniciar solo un servicio
docker compose restart backend

# Detener todo
docker compose down

# Detener y BORRAR la base de datos (cuidado)
docker compose down -v
```

---

## 🗄️ Acceso directo a PostgreSQL

```bash
# Entrar al contenedor de PostgreSQL
docker compose exec db psql -U osafael -d shopping_cart

# Comandos útiles dentro de psql:
\dt                          -- ver todas las tablas
SELECT * FROM usuarios;      -- ver usuarios registrados
SELECT * FROM productos;     -- ver productos
SELECT * FROM pedidos;       -- ver pedidos
SELECT * FROM carrito_items; -- ver items en carritos
\q                           -- salir
```

---

## 🔧 Solución de problemas

### ❌ Error: puerto 80 en uso
```bash
# Windows: ver qué usa el puerto
netstat -ano | findstr :80
# Cambiar el puerto en docker-compose.yml: "8080:80"
```

### ❌ Error: puerto 8000 en uso
```bash
# Cambiar en docker-compose.yml: "8001:8000"
# Y actualizar environment.ts en Angular: apiUrl: 'http://localhost:8001'
```

### ❌ Angular muestra pantalla en blanco
```bash
docker compose logs angular
# Si dice "nginx: [error]" espera 1 minuto más y recarga
```

### ❌ Backend no conecta a la BD
```bash
docker compose logs backend
# Si dice "could not connect to server", espera que el healthcheck de postgres pase
docker compose restart backend
```

### ❌ Cambié código y no se refleja
```bash
docker compose down
docker compose up --build
```

---

## ✅ Buenas prácticas implementadas

| Aspecto | Implementación |
|---|---|
| 🔐 Seguridad | Contraseñas con bcrypt, JWT con expiración de 60 min |
| 👥 Roles | cliente/admin con protección por guard en Angular y FastAPI |
| ✅ Validación | Pydantic en backend, ReactiveFormsModule en Angular |
| 💰 Precios | Congelados al momento de agregar al carrito |
| 🗃️ Soft delete | Productos se desactivan, no se borran |
| 🏃 Performance | Índices en BD, lazy loading en Angular |
| 📊 Dashboard | Métricas en tiempo real con Plotly (Streamlit) |
| 📄 Reportes | PDFs profesionales con ReportLab |
| 🐳 Docker | 4 servicios con healthchecks y dependencias correctas |
| 📖 Docs | Swagger autogenerado en /docs |
