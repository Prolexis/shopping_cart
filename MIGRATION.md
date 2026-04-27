# Guía de Migración: Shopping Cart System (Sin Docker)

Este documento detalla los pasos necesarios para migrar y ejecutar la aplicación en un entorno local (Windows/Linux) sin utilizar contenedores Docker.

## 1. Requisitos del Sistema

Para ejecutar la aplicación localmente, debe instalar las siguientes herramientas:

- **PostgreSQL 14+**: Base de datos relacional.
- **Python 3.10+**: Para el Backend (FastAPI) y el Dashboard (Streamlit).
- **Node.js 18+ y npm**: Para el Frontend (Angular 17).
- **Git**: Para clonar el repositorio (si aplica).

## 2. Configuración de la Base de Datos (PostgreSQL)

Docker gestionaba automáticamente la base de datos. Para la configuración manual:

1. Instale PostgreSQL en su PC.
2. Abra la consola de PostgreSQL (`psql`) o use una herramienta como pgAdmin.
3. Cree el usuario y la base de datos:
   ```sql
   CREATE USER osafael WITH PASSWORD 'osafael456';
   CREATE DATABASE shopping_cart OWNER osafael;
   GRANT ALL PRIVILEGES ON DATABASE shopping_cart TO osafael;
   ```
4. Importe los datos iniciales desde la raíz del proyecto:
   ```bash
   psql -U osafael -d shopping_cart -f seed.sql
   ```

## 3. Instalación Automatizada

Hemos proporcionado scripts para facilitar la configuración de los entornos virtuales y la instalación de dependencias.

### En Windows:
1. Abra una terminal (CMD o PowerShell).
2. Ejecute: `scripts\setup_windows.bat`

### En Linux/macOS:
1. Abra una terminal.
2. Dé permisos de ejecución: `chmod +x scripts/*.sh`
3. Ejecute: `./scripts/setup_linux.sh`

## 4. Ajustes Manuales de Configuración

Si decide no usar los scripts, debe realizar estos cambios manualmente:

### Backend (`backend/.env`)
Cambie la URL de la base de datos para apuntar a `localhost`:
```env
DATABASE_URL=postgresql://osafael:osafael456@localhost:5432/shopping_cart
```

### Frontend Angular (`src/environments/environment.ts`)
Asegúrese de que el `apiUrl` sea el correcto:
```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8000'
};
```

## 5. Ejecución de los Servicios

Puede usar los scripts de ejecución o iniciar cada componente por separado:

### Iniciar todo (Recomendado):
- **Windows**: `scripts\run_all.bat`
- **Linux**: `./scripts/run_all.sh`

### Iniciar por separado:

1. **Backend**:
   ```bash
   cd backend
   # Activar venv (Scripts\activate en Windows, source venv/bin/activate en Linux)
   uvicorn app.main:app --reload --port 8000
   ```

2. **Dashboard (Streamlit)**:
   ```bash
   cd frontend-streamlit
   # Activar venv
   streamlit run app.py --server.port 8501
   ```

3. **Frontend (Angular)**:
   ```bash
   cd frontend-angular
   npm start
   ```

## 6. Criterios de Prueba y Verificación

Para asegurar que la migración fue exitosa, verifique:

1. **Backend**: Acceda a `http://localhost:8000/docs`. Debería ver la documentación interactiva de Swagger.
2. **Base de Datos**: Use el endpoint `GET /productos` en Swagger para verificar que los datos de `seed.sql` están presentes.
3. **Angular**: Acceda a `http://localhost:4200`. Inicie sesión y verifique que puede ver los productos y agregar al carrito.
4. **Dashboard**: Acceda a `http://localhost:8501`. Verifique que las gráficas de ventas y reportes cargan correctamente.

## 7. Compatibilidad entre Sistemas Operativos

- **Windows**: Compatible mediante `.bat` y PowerShell.
- **Linux (Ubuntu/Debian)**: Compatible mediante `.sh`. Requiere `python3-venv` instalado.
- **macOS**: Compatible mediante `.sh`. Asegúrese de tener PostgreSQL instalado vía Homebrew.
