# 📁 Estructura del Proyecto Karat

## 🎯 Organización Profesional

Proyecto organizado siguiendo mejores prácticas de FastAPI y arquitectura modular.

---

## 📂 Estructura de Directorios

```
karat_back/
│
├── app/                          # 📦 Aplicación principal
│   ├── __init__.py              # Paquete app (v0.50)
│   │
│   ├── core/                    # ⚙️ Configuración central
│   │   ├── __init__.py
│   │   ├── auth.py              # Autenticación JWT
│   │   ├── config.py            # Variables de configuración
│   │   └── database.py          # Conexión a PostgreSQL
│   │
│   ├── models/                  # 🗄️ Modelos de BD (SQLAlchemy)
│   │   ├── __init__.py         # Exporta todos los modelos
│   │   ├── base.py             # Base y enums compartidos
│   │   ├── user.py             # Modelo de usuarios
│   │   ├── company.py          # Empresa y suscripciones
│   │   ├── product.py          # Productos y catálogo
│   │   ├── customer.py         # Clientes y países
│   │   └── sale.py             # Ventas y transacciones
│   │
│   ├── schemas/                 # ✅ Validaciones (Pydantic)
│   │   ├── __init__.py
│   │   └── schemas.py           # Todos los schemas
│   │
│   ├── crud/                    # 📝 Operaciones CRUD
│   │   ├── __init__.py
│   │   ├── crud_base.py         # CRUD de usuarios
│   │   ├── crud_companies.py    # CRUD de empresas
│   │   ├── crud_customers.py    # CRUD de clientes
│   │   ├── crud_products.py     # CRUD de productos
│   │   ├── crud_reports.py      # CRUD de reportes
│   │   └── crud_sales.py        # CRUD de ventas
│   │
│   └── main.py                  # 🚀 Aplicación FastAPI
│
├── alembic/                     # 🔄 Migraciones de BD
│   ├── env.py
│   ├── versions/
│   └── ...
│
├── docs/                        # 📚 Documentación
│   ├── API_ENDPOINTS.md
│   ├── AUTH_DOCUMENTATION.md
│   ├── CUSTOMERS_DOCUMENTATION.md
│   ├── INTERNATIONAL_DOCUMENTS.md
│   ├── POSTGRESQL_SETUP.md
│   ├── QUICKSTART.md
│   ├── REPORTS_DOCUMENTATION.md
│   ├── REPORTS_SUMMARY.md
│   ├── SALES_DOCUMENTATION.md
│   └── SYSTEM_CHECKLIST.md
│
├── scripts/                     # 🔧 Scripts de utilidad
│   ├── check_enum.py
│   ├── init_countries.py
│   ├── init_subscription_plans.py
│   ├── setup_postgresql.py
│   └── update_enum_superuser.py
│
├── tests/                       # 🧪 Tests
│   ├── test_auth.py
│   ├── test_customers.py
│   ├── test_plans_features.py
│   ├── test_products.py
│   └── test_subscription_plan.py
│
├── .env                         # 🔒 Variables de entorno
├── .gitignore                   # 🚫 Archivos ignorados
├── alembic.ini                  # ⚙️ Configuración Alembic
├── karat.db                     # 💾 Base de datos local
├── README.md                    # 📖 Documentación principal
└── requirements.txt             # 📦 Dependencias Python
```

---

## 🎯 Convenciones de Importación

### ✅ Imports Correctos:

```python
# Modelos
from app.models import User, Company, Sale

# Schemas
from app.schemas import UserCreate, SaleResponse

# CRUD
from app.crud.crud_companies import get_company
from app.crud import crud_base as crud

# Core
from app.core.database import get_db
from app.core.config import SECRET_KEY
from app.core import auth
```

### ❌ Imports Obsoletos (NO usar):

```python
# Antiguo (ya no funciona)
import models
from database import get_db
import crud
```

---

## 🚀 Comandos Principales

### Ejecutar servidor:
```bash
uvicorn app.main:app --reload
```

### Ejecutar scripts:
```bash
python scripts/init_countries.py
python scripts/init_subscription_plans.py
```

### Ejecutar tests:
```bash
pytest tests/
```

### Migraciones:
```bash
alembic revision --autogenerate -m "descripcion"
alembic upgrade head
```

---

## 📊 Estadísticas del Proyecto

| Componente | Cantidad |
|------------|----------|
| Modelos SQLAlchemy | 13 |
| Schemas Pydantic | ~60 |
| Endpoints API | ~80 |
| Operaciones CRUD | 6 módulos |
| Scripts de utilidad | 5 |
| Tests | 5 |
| Documentación | 10 archivos |

---

## 🎨 Ventajas de esta Estructura

✅ **Modular:** Cada componente en su lugar  
✅ **Escalable:** Fácil agregar nuevas features  
✅ **Profesional:** Sigue estándares de la industria  
✅ **Mantenible:** Fácil de entender y modificar  
✅ **Testeable:** Tests organizados por módulo  
✅ **Documentado:** Documentación centralizada  

---

## 🔄 Historial de Refactorización

1. ✅ Crear `docs/` - Documentación
2. ✅ Crear `scripts/` - Scripts de utilidad
3. ✅ Crear `tests/` - Tests organizados
4. ✅ Crear `app/core/` - Configuración central
5. ✅ Crear `app/models/` - Modelos de BD
6. ✅ Crear `app/crud/` - Operaciones CRUD
7. ✅ Crear `app/schemas/` - Validaciones
8. ✅ Mover `main.py` a `app/`

**Estado:** ✅ Organización 100% completada

---

## 📝 Notas Importantes

### Para nuevos desarrolladores:

1. **Estructura estándar FastAPI** - Fácil de entender
2. **Imports absolutos** - Usar `from app.X import Y`
3. **Documentación completa** - Ver carpeta `docs/`
4. **Tests incluidos** - Ver carpeta `tests/`

### Para ejecutar en producción:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

**Versión:** 0.50  
**Última actualización:** Octubre 2025  
**Estado:** ✅ Producción Ready

