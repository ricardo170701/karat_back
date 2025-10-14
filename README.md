# Karat API

API desarrollada con FastAPI para el proyecto Karat. Sistema de gestión de empresas, usuarios y planes de suscripción con autenticación JWT.

## 🚀 Características

- ✅ Autenticación JWT completa
- ✅ Sistema de roles jerárquico (SUPERUSER, Owner, Admin, Employee)
- ✅ Multi-tenancy con aislamiento de datos por empresa
- ✅ CRUD de Usuarios, Empresas y Planes de Suscripción
- ✅ Protección de rutas por permisos
- ✅ Validaciones y manejo de errores
- ✅ Base de datos PostgreSQL con Docker
- ✅ Migraciones con Alembic
- ✅ Documentación interactiva con Swagger

## 📦 Instalación

1. Crear un entorno virtual:

```bash
python -m venv venv
```

2. Activar el entorno virtual:

```bash
# En Windows
venv\Scripts\activate

# En Linux/Mac
source venv/bin/activate
```

3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

4. Configurar variables de entorno (opcional):

```bash
# Crear archivo .env en la raíz del proyecto
DATABASE_URL=sqlite:///./karat.db
SECRET_KEY=tu_clave_secreta_aqui
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 🏃 Ejecución

### Opción 1: Con Docker (Recomendado) 🐳

```bash
# Iniciar servicios (API + PostgreSQL)
docker-compose up -d

# Ver logs
docker-compose logs -f api

# Inicializar datos (se ejecutan automáticamente al iniciar)
docker-compose exec api python scripts/init_countries.py
docker-compose exec api python scripts/init_subscription_plans.py
docker-compose exec api python scripts/init_superadmin.py
docker-compose exec api python scripts/init_demo_companies.py
```

La API estará disponible en: http://localhost:8000

### Opción 2: Desarrollo Local (sin Docker)

```bash
uvicorn app.main:app --reload
```

### Opción 3: Usando Makefile (más fácil)

```bash
make up          # Iniciar servicios
make logs        # Ver logs
make init        # Inicializar TODOS los datos (países, planes, superadmin, empresas demo)
make init-basic  # Inicializar solo datos básicos (países y planes)
make down        # Detener servicios
make help        # Ver todos los comandos
```

## 📚 Documentación

- **Documentación interactiva (Swagger):** http://localhost:8000/docs
- **Documentación alternativa (ReDoc):** http://localhost:8000/redoc

### 📁 Documentación Detallada (carpeta `docs/`)

- 🚀 **[Inicio Rápido](docs/QUICKSTART.md)** - Guía rápida para empezar
- 🐳 **[Guía de Docker](docs/DOCKER_GUIDE.md)** - Dockerización y deployment
- 🔐 **[Autenticación](docs/AUTH_DOCUMENTATION.md)** - Documentación completa de JWT
- 🔑 **[Roles y Permisos](docs/ROLES_Y_PERMISOS.md)** - Sistema de autorización y SUPERUSER
- 📋 **[Endpoints de API](docs/API_ENDPOINTS.md)** - Lista completa de endpoints
- 👥 **[Sistema de Clientes](docs/CUSTOMERS_DOCUMENTATION.md)** - Gestión de clientes
- 💳 **[Sistema de Ventas](docs/SALES_DOCUMENTATION.md)** - Transacciones y carrito
- 📊 **[Sistema de Reportes](docs/REPORTS_DOCUMENTATION.md)** - Reportes y estadísticas
- 🌍 **[Documentos Internacionales](docs/INTERNATIONAL_DOCUMENTS.md)** - Sistema de identificación
- 🗄️ **[PostgreSQL Setup](docs/POSTGRESQL_SETUP.md)** - Configuración de base de datos
- 📁 **[Estructura del Proyecto](docs/PROJECT_STRUCTURE.md)** - Organización del código
- ✅ **[System Checklist](docs/SYSTEM_CHECKLIST.md)** - Estado del proyecto (50% completado)

## 🔐 Autenticación

### Registro de Usuario

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "nombre": "John",
    "apellido": "Doe",
    "password": "securePassword123"
  }'
```

### Inicio de Sesión

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=johndoe&password=securePassword123"
```

### Usar el Token

```bash
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer <tu_token_aqui>"
```

## 📋 Endpoints Principales

### Autenticación

- `POST /auth/register` - Registrar nuevo usuario
- `POST /auth/login` - Iniciar sesión (obtener token JWT)
- `GET /auth/me` - Obtener usuario actual (requiere autenticación)

### Usuarios

- `POST /users/` - Crear usuario (Admin/Owner) 🔒
- `GET /users/` - Listar usuarios 🔒
- `GET /users/{user_id}` - Obtener usuario 🔒
- `PUT /users/{user_id}` - Actualizar usuario 🔒
- `DELETE /users/{user_id}` - Eliminar usuario (Admin/Owner) 🔒

### Empresas

- `POST /companies/` - Crear empresa 🔒
- `GET /companies/` - Listar empresas 🔒
- `GET /companies/{company_id}` - Obtener empresa con plan y usuarios 🔒
- `PUT /companies/{company_id}` - Actualizar empresa (Admin/Owner) 🔒
- `DELETE /companies/{company_id}` - Eliminar empresa (Owner) 🔒
- `GET /companies/{company_id}/users` - Usuarios de una empresa 🔒

### Planes de Suscripción

- `POST /subscription-plans/` - Crear plan (Admin/Owner) 🔒
- `GET /subscription-plans/` - Listar planes
- `GET /subscription-plans/{plan_id}` - Obtener plan
- `GET /subscription-plans/type/{plan_type}` - Obtener plan por tipo
- `PUT /subscription-plans/{plan_id}` - Actualizar plan (Admin/Owner) 🔒
- `DELETE /subscription-plans/{plan_id}` - Eliminar plan (Admin/Owner) 🔒

### Características de Planes (Features)

- `POST /subscription-plans/{plan_id}/features` - Agregar característica (Admin/Owner) 🔒
- `GET /subscription-plans/{plan_id}/features` - Listar características
- `GET /subscription-plans/{plan_id}/features/{feature_id}` - Obtener característica
- `PUT /subscription-plans/{plan_id}/features/{feature_id}` - Actualizar característica (Admin/Owner) 🔒
- `DELETE /subscription-plans/{plan_id}/features/{feature_id}` - Eliminar característica (Admin/Owner) 🔒

### Productos (Catálogo Maestro)

- `POST /products/` - Crear producto base 🔒
- `GET /products/` - Listar catálogo de productos
- `GET /products/{product_id}` - Obtener producto
- `PUT /products/{product_id}` - Actualizar producto 🔒
- `DELETE /products/{product_id}` - Eliminar producto (Admin/Owner) 🔒

### Productos por Empresa

- `POST /companies/{company_id}/products` - Agregar producto a empresa 🔒
- `GET /companies/{company_id}/products` - Listar productos de empresa 🔒
- `GET /companies/{company_id}/products/{company_product_id}` - Obtener producto específico 🔒
- `PUT /companies/{company_id}/products/{company_product_id}` - Actualizar producto 🔒
- `PATCH /companies/{company_id}/products/{company_product_id}/stock` - Actualizar stock 🔒
- `DELETE /companies/{company_id}/products/{company_product_id}` - Eliminar producto de empresa 🔒
- `GET /companies/{company_id}/products/alerts/low-stock` - Productos con stock bajo 🔒

### Clientes (Catálogo Maestro)

- `POST /customers/` - Crear cliente base 🔒
- `GET /customers/` - Listar catálogo de clientes
- `GET /customers/with-companies` - Listar todos con empresas asociadas 🔒
- `GET /customers/search` - Buscar clientes 🔒
- `GET /customers/{customer_id}` - Obtener cliente
- `PUT /customers/{customer_id}` - Actualizar cliente 🔒
- `DELETE /customers/{customer_id}` - Eliminar cliente (Admin/Owner) 🔒

### Clientes por Empresa

- `POST /companies/{company_id}/customers` - Asociar cliente a empresa 🔒
- `GET /companies/{company_id}/customers` - Listar clientes de empresa 🔒
- `GET /companies/{company_id}/customers/{company_customer_id}` - Obtener cliente específico 🔒
- `PUT /companies/{company_id}/customers/{company_customer_id}` - Actualizar info del cliente 🔒
- `DELETE /companies/{company_id}/customers/{company_customer_id}` - Desasociar cliente 🔒
- `GET /companies/{company_id}/customers/vip` - Listar clientes VIP 🔒
- `GET /companies/{company_id}/customers/top` - Top clientes por gasto 🔒
- `GET /companies/{company_id}/customers/blocked` - Clientes bloqueados 🔒

### Configuración (Países y Documentos)

- `GET /config/countries` - Listar países disponibles
- `GET /config/countries/{country_code}` - Obtener país con tipos de documento
- `GET /config/countries/{country_code}/document-types` - Listar tipos de documento por país

### Reportes y Estadísticas

- `GET /companies/{company_id}/reports/daily` - Reporte diario (reemplaza cuaderno manual) 🔒
- `GET /companies/{company_id}/reports/period` - Reporte por rango de fechas 🔒
- `GET /companies/{company_id}/reports/products` - Reporte de productos más vendidos 🔒
- `GET /companies/{company_id}/reports/customers` - Reporte de mejores clientes 🔒
- `GET /companies/{company_id}/reports/dashboard` - Dashboard con métricas principales 🔒
- `GET /companies/{company_id}/reports/hourly` - Ventas por hora del día 🔒
- `GET /companies/{company_id}/reports/categories` - Ventas por categoría 🔒
- `GET /companies/{company_id}/reports/inventory` - Reporte completo de inventario 🔒
- `GET /companies/{company_id}/reports/monthly-comparison` - Comparación mensual 🔒

🔒 = Requiere autenticación

## 🎭 Roles de Usuario

- **EMPLOYEE** - Usuario básico (rol por defecto)
- **ADMIN** - Puede gestionar usuarios, empresas y planes
- **OWNER** - Permisos completos, puede eliminar empresas

## 🗄️ Estructura de la Base de Datos

- **users** - Usuarios del sistema
- **companies** - Empresas registradas
- **subscription_plans** - Planes de suscripción (FREE, ESENCIAL, PRO)
- **plan_features** - Características de cada plan

## 🛠️ Tecnologías

- **FastAPI** - Framework web
- **SQLAlchemy** - ORM
- **Alembic** - Migraciones de base de datos
- **Pydantic** - Validación de datos
- **JWT** - Autenticación con tokens
- **Passlib + Bcrypt** - Hash de contraseñas
- **SQLite/PostgreSQL** - Base de datos

## 📝 Notas

- La SECRET_KEY en `config.py` debe cambiarse en producción
- Los tokens JWT expiran en 30 minutos (configurable)
- Las contraseñas se almacenan hasheadas con bcrypt
- CORS está configurado para permitir todos los orígenes en desarrollo
