# 🐳 Docker Quick Start - Karat API

## ⚡ Inicio Rápido (3 Pasos)

### 1. Configurar Variables de Entorno

```bash
cp env.example .env
# Editar .env con tus valores
```

### 2. Iniciar Servicios

```bash
docker-compose up -d
```

### 3. Inicializar Datos

```bash
docker-compose exec api python scripts/init_countries.py
docker-compose exec api python scripts/init_subscription_plans.py
```

## ✅ ¡Listo!

- **API:** http://localhost:8000
- **Docs:** http://localhost:8000/docs

---

## 📦 Servicios Incluidos

| Servicio   | Puerto | Descripción         |
| ---------- | ------ | ------------------- |
| API        | 8000   | Karat FastAPI       |
| PostgreSQL | 5432   | Base de datos       |
| PgAdmin    | 5050   | Admin BD (solo dev) |

---

## 🛠️ Comandos Útiles

```bash
# Ver logs
docker-compose logs -f api

# Detener todo
docker-compose down

# Reiniciar API
docker-compose restart api

# Entrar al contenedor
docker-compose exec api sh

# Ver ayuda completa
make help
```

---

## 📚 Documentación Completa

Ver **[docs/DOCKER_GUIDE.md](docs/DOCKER_GUIDE.md)** para documentación detallada.

---

**🐳 Dockerizado y listo para producción!**
