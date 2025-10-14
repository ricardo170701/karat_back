# 🐳 Guía de Docker - Karat API

## 📋 Contenido

1. [Instalación](#instalación)
2. [Desarrollo Local](#desarrollo-local)
3. [Producción](#producción)
4. [Comandos Útiles](#comandos-útiles)
5. [Troubleshooting](#troubleshooting)

---

## 🚀 Instalación

### Prerrequisitos

- Docker Desktop instalado ([descargar](https://www.docker.com/products/docker-desktop))
- Docker Compose instalado (incluido en Docker Desktop)

---

## 💻 Desarrollo Local

### 1. Configurar Variables de Entorno

```bash
# Copiar el archivo de ejemplo
cp env.example .env

# Editar .env con tus valores
nano .env  # o usa tu editor favorito
```

### 2. Iniciar los Servicios

```bash
# Iniciar API + PostgreSQL
docker-compose up -d

# Ver los logs
docker-compose logs -f api
```

### 3. Acceder a la API

- **API:** http://localhost:8000
- **Docs (Swagger):** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### 4. Inicializar Datos (Primera vez)

```bash
# Inicializar países y tipos de documento
docker-compose exec api python scripts/init_countries.py

# Inicializar planes de suscripción
docker-compose exec api python scripts/init_subscription_plans.py
```

### 5. Modo Desarrollo (con PgAdmin)

```bash
# Iniciar con PgAdmin para gestionar la BD
docker-compose --profile dev up -d

# PgAdmin disponible en: http://localhost:5050
```

---

## 🏭 Producción

### 1. Build de la Imagen

```bash
# Build de producción
docker build -t karat-api:latest .

# Con multi-stage (optimizado)
docker build -t karat-api:prod --target production .
```

### 2. Ejecutar en Producción

```bash
# Configurar variables de entorno de producción
export DATABASE_URL="postgresql://user:pass@host:5432/db"
export SECRET_KEY="tu-clave-super-secreta"

# Ejecutar contenedor
docker run -d \
  --name karat-api \
  -p 8000:8000 \
  -e DATABASE_URL=$DATABASE_URL \
  -e SECRET_KEY=$SECRET_KEY \
  karat-api:latest
```

### 3. Docker Compose en Producción

```bash
# Usar variables de entorno de producción
docker-compose -f docker-compose.yml up -d --build

# Sin PgAdmin (solo API + BD)
docker-compose up -d api postgres
```

---

## 🛠️ Comandos Útiles

### Gestión de Contenedores

```bash
# Ver servicios corriendo
docker-compose ps

# Ver logs
docker-compose logs -f api      # API
docker-compose logs -f postgres # PostgreSQL

# Reiniciar servicios
docker-compose restart api

# Detener todo
docker-compose down

# Detener y eliminar volúmenes (CUIDADO: borra la BD)
docker-compose down -v
```

### Ejecutar Comandos en Contenedores

```bash
# Entrar al contenedor de la API
docker-compose exec api sh

# Ejecutar migraciones
docker-compose exec api alembic upgrade head

# Crear nueva migración
docker-compose exec api alembic revision --autogenerate -m "descripcion"

# Ejecutar scripts
docker-compose exec api python scripts/init_countries.py
```

### Base de Datos

```bash
# Conectar a PostgreSQL
docker-compose exec postgres psql -U karat_user -d karat_db

# Backup de la BD
docker-compose exec postgres pg_dump -U karat_user karat_db > backup.sql

# Restaurar backup
docker-compose exec -T postgres psql -U karat_user karat_db < backup.sql
```

### Desarrollo

```bash
# Rebuild después de cambios en Dockerfile
docker-compose up -d --build

# Ver uso de recursos
docker stats karat_api

# Limpiar imágenes antiguas
docker system prune -a
```

---

## 🔧 Configuración Avanzada

### Variables de Entorno (.env)

```env
# Base de Datos
DATABASE_NAME=karat_db
DATABASE_USER=karat_user
DATABASE_PASSWORD=super-secure-password
DATABASE_PORT=5432

# API
API_PORT=8000
SECRET_KEY=cambiar-en-produccion-a-clave-larga-y-segura
ACCESS_TOKEN_EXPIRE_MINUTES=30

# PgAdmin (Desarrollo)
PGADMIN_EMAIL=admin@karat.local
PGADMIN_PASSWORD=admin
PGADMIN_PORT=5050
```

### Personalizar Docker Compose

```yaml
# docker-compose.override.yml (para desarrollo local)
version: "3.8"
services:
  api:
    volumes:
      - ./app:/app/app # Hot reload en desarrollo
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🐛 Troubleshooting

### Problema: "Port already in use"

```bash
# Ver qué está usando el puerto
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/Mac

# Cambiar el puerto en .env
API_PORT=8080
```

### Problema: "Connection refused" a PostgreSQL

```bash
# Verificar que PostgreSQL esté corriendo
docker-compose ps

# Ver logs de PostgreSQL
docker-compose logs postgres

# Esperar a que PostgreSQL esté listo
docker-compose exec postgres pg_isready -U karat_user
```

### Problema: "Migraciones fallan"

```bash
# Entrar al contenedor
docker-compose exec api sh

# Verificar conexión a BD
python -c "from app.core.database import engine; print(engine.url)"

# Aplicar migraciones manualmente
alembic upgrade head
```

### Problema: "No se reflejan los cambios en el código"

```bash
# Rebuild de la imagen
docker-compose up -d --build

# O reiniciar el servicio
docker-compose restart api
```

### Problema: "Limpiar todo y empezar de nuevo"

```bash
# CUIDADO: Esto borra TODO (incluyendo datos)
docker-compose down -v
docker system prune -a
docker-compose up -d --build
```

---

## 📊 Arquitectura Docker

```
┌─────────────────────────────────────────┐
│         Docker Compose Network          │
│                                         │
│  ┌──────────────┐   ┌───────────────┐  │
│  │   Karat API  │   │  PostgreSQL   │  │
│  │  (Port 8000) │◄──┤  (Port 5432)  │  │
│  └──────────────┘   └───────────────┘  │
│         │                               │
│         │ (Opcional Dev Mode)           │
│         ▼                               │
│  ┌──────────────┐                      │
│  │   PgAdmin    │                      │
│  │  (Port 5050) │                      │
│  └──────────────┘                      │
└─────────────────────────────────────────┘
         │
         ▼
   Host (localhost)
```

---

## 🎯 Flujo de Trabajo Recomendado

### Para Desarrollo:

```bash
# 1. Iniciar servicios con hot reload
docker-compose --profile dev up -d

# 2. Ver logs en tiempo real
docker-compose logs -f api

# 3. Hacer cambios en el código (se reflejan automáticamente)

# 4. Acceder a PgAdmin para ver la BD
# http://localhost:5050
```

### Para Producción:

```bash
# 1. Configurar .env con valores de producción
# 2. Build de imagen optimizada
docker build -t karat-api:v1.0 .

# 3. Push a registry (opcional)
docker tag karat-api:v1.0 your-registry/karat-api:v1.0
docker push your-registry/karat-api:v1.0

# 4. Deploy en servidor
docker-compose up -d --build
```

---

## 📦 Servicios Incluidos

| Servicio     | Puerto | Descripción                    |
| ------------ | ------ | ------------------------------ |
| **api**      | 8000   | Karat API (FastAPI)            |
| **postgres** | 5432   | Base de datos PostgreSQL 15    |
| **pgadmin**  | 5050   | Administrador de BD (dev only) |

---

## 🔐 Seguridad

### Producción:

1. ✅ Cambiar `SECRET_KEY` a un valor seguro
2. ✅ Usar contraseñas fuertes para PostgreSQL
3. ✅ No exponer puerto de PostgreSQL al host
4. ✅ Usuario no-root en contenedor
5. ✅ Variables de entorno desde archivo `.env`

### Generar SECRET_KEY segura:

```bash
# Python
python -c "import secrets; print(secrets.token_urlsafe(32))"

# OpenSSL
openssl rand -hex 32
```

---

## 🚀 Quick Start (3 comandos)

```bash
# 1. Copiar configuración
cp env.example .env

# 2. Iniciar todo
docker-compose up -d

# 3. Ver la API
curl http://localhost:8000/
```

**¡Listo! API corriendo en Docker 🐳✨**

---

## 📝 Notas Importantes

- **Volúmenes persistentes:** Los datos de PostgreSQL se guardan en `postgres_data`
- **Hot reload:** En desarrollo, los cambios de código se reflejan automáticamente
- **Health checks:** PostgreSQL tiene health check antes de iniciar la API
- **Logs:** Usa `docker-compose logs -f` para debug
- **Backup:** Siempre haz backup del volumen `postgres_data` en producción

---

**Última actualización:** Octubre 2025  
**Versión Docker:** 1.0  
**Estado:** ✅ Listo para producción
