# 🔐 Sistema de Roles y Permisos - Karat API

## 📋 Índice

- [Descripción General](#descripción-general)
- [Jerarquía de Roles](#jerarquía-de-roles)
- [Permisos Detallados](#permisos-detallados)
- [Funciones de Autorización](#funciones-de-autorización)
- [Uso en Endpoints](#uso-en-endpoints)
- [Ejemplos de Casos de Uso](#ejemplos-de-casos-de-uso)

---

## 🎯 Descripción General

Karat utiliza un **sistema de roles jerárquico** para controlar el acceso a recursos y operaciones. El sistema está diseñado para soportar **multi-tenancy** (múltiples empresas) con un superusuario global.

### Características Clave

- ✅ **Multi-tenancy**: Aislamiento de datos por empresa
- ✅ **SUPERADMIN global**: Acceso total al sistema
- ✅ **Roles específicos por empresa**: OWNER, ADMIN, EMPLOYEE
- ✅ **Verificación automática de acceso**: A nivel de endpoint

---

## 👥 Jerarquía de Roles

### 1. 🔑 **SUPERUSER** (Superadministrador)

**Descripción:** Usuario con acceso total al sistema, no pertenece a ninguna empresa.

**Características:**

- `company_id = NULL` (no asociado a empresa)
- Acceso a **TODAS** las empresas
- Puede crear, editar y eliminar cualquier recurso
- Gestiona planes de suscripción
- Ideal para administradores del sistema

**Credenciales por defecto (desarrollo):**

```
Username: superadmin
Password: SuperAdmin2024!
Email: superadmin@karat.com
```

---

### 2. 👔 **OWNER** (Dueño de Empresa)

**Descripción:** Propietario de la empresa con permisos totales sobre su empresa.

**Características:**

- `company_id` = ID de su empresa
- Acceso total a su empresa
- Puede eliminar la empresa
- Puede crear/eliminar usuarios ADMIN y EMPLOYEE
- Puede modificar plan de suscripción

**Permisos:**

- ✅ Todas las operaciones en su empresa
- ✅ Gestión de usuarios de su empresa
- ✅ Configuración de empresa
- ❌ No puede acceder a otras empresas
- ❌ No puede crear/eliminar planes de suscripción

---

### 3. 🛡️ **ADMIN** (Administrador)

**Descripción:** Administrador de la empresa con permisos casi completos.

**Características:**

- `company_id` = ID de su empresa
- Puede gestionar usuarios (excepto OWNER)
- Puede gestionar todos los recursos de la empresa

**Permisos:**

- ✅ Crear/editar/eliminar productos
- ✅ Crear/editar/eliminar clientes
- ✅ Crear/editar/eliminar ventas
- ✅ Ver todos los reportes
- ✅ Crear usuarios ADMIN y EMPLOYEE
- ❌ No puede eliminar la empresa
- ❌ No puede modificar el OWNER
- ❌ No puede acceder a otras empresas

---

### 4. 👤 **EMPLOYEE** (Empleado)

**Descripción:** Empleado con permisos limitados para operaciones diarias.

**Características:**

- `company_id` = ID de su empresa
- Puede realizar operaciones básicas
- Solo acceso a su empresa

**Permisos:**

- ✅ Crear/editar productos (con límites)
- ✅ Crear/editar clientes
- ✅ Crear/editar ventas
- ✅ Ver reportes básicos
- ❌ No puede eliminar recursos importantes
- ❌ No puede gestionar usuarios
- ❌ No puede acceder a configuración de empresa

---

## 🔒 Permisos Detallados

### Tabla de Permisos

| Recurso / Acción           | SUPERUSER | OWNER | ADMIN | EMPLOYEE |
| -------------------------- | :-------: | :---: | :---: | :------: |
| **Empresas**               |
| Ver todas las empresas     |    ✅     |  ❌   |  ❌   |    ❌    |
| Ver su empresa             |    ✅     |  ✅   |  ✅   |    ✅    |
| Crear empresa              |    ✅     |  ❌   |  ❌   |    ❌    |
| Editar empresa             |    ✅     |  ✅   |  ✅   |    ❌    |
| Eliminar empresa           |    ✅     |  ✅   |  ❌   |    ❌    |
| **Planes de Suscripción**  |
| Ver planes                 |    ✅     |  ✅   |  ✅   |    ✅    |
| Crear/Editar planes        |    ✅     |  ❌   |  ❌   |    ❌    |
| Eliminar planes            |    ✅     |  ❌   |  ❌   |    ❌    |
| **Usuarios**               |
| Ver usuarios de su empresa |    ✅     |  ✅   |  ✅   |    ❌    |
| Crear SUPERUSER            |    ✅     |  ❌   |  ❌   |    ❌    |
| Crear OWNER                |    ✅     |  ❌   |  ❌   |    ❌    |
| Crear ADMIN/EMPLOYEE       |    ✅     |  ✅   |  ✅   |    ❌    |
| Editar usuarios            |    ✅     |  ✅   |  ✅   |    ❌    |
| Eliminar usuarios          |    ✅     |  ✅   |  ✅   |    ❌    |
| **Productos**              |
| Ver productos              |    ✅     |  ✅   |  ✅   |    ✅    |
| Crear productos            |    ✅     |  ✅   |  ✅   |    ✅    |
| Editar productos           |    ✅     |  ✅   |  ✅   |    ✅    |
| Eliminar productos         |    ✅     |  ✅   |  ✅   |    ❌    |
| **Clientes**               |
| Ver clientes               |    ✅     |  ✅   |  ✅   |    ✅    |
| Crear clientes             |    ✅     |  ✅   |  ✅   |    ✅    |
| Editar clientes            |    ✅     |  ✅   |  ✅   |    ✅    |
| Eliminar clientes          |    ✅     |  ✅   |  ✅   |    ❌    |
| **Ventas**                 |
| Ver ventas                 |    ✅     |  ✅   |  ✅   |    ✅    |
| Crear ventas               |    ✅     |  ✅   |  ✅   |    ✅    |
| Completar ventas           |    ✅     |  ✅   |  ✅   |    ✅    |
| Cancelar ventas            |    ✅     |  ✅   |  ✅   |    ❌    |
| Reembolsar ventas          |    ✅     |  ✅   |  ✅   |    ❌    |
| **Reportes**               |
| Ver todos los reportes     |    ✅     |  ✅   |  ✅   |    ✅    |
| Exportar reportes          |    ✅     |  ✅   |  ✅   |    ❌    |

---

## 🛠️ Funciones de Autorización

### En `app/core/auth.py`

#### 1. `get_current_user()`

Obtiene el usuario desde el token JWT.

```python
current_user = Depends(auth.get_current_user)
```

#### 2. `get_current_active_user()`

Verifica que el usuario esté activo.

```python
current_user = Depends(auth.get_current_active_user)
```

**Requiere:** Usuario autenticado y activo

---

#### 3. `get_current_admin_user()`

Verifica que el usuario sea ADMIN, OWNER o SUPERUSER.

```python
current_user = Depends(auth.get_current_admin_user)
```

**Requiere:** Rol ADMIN, OWNER o SUPERUSER

---

#### 4. `get_current_owner_user()`

Verifica que el usuario sea OWNER o SUPERUSER.

```python
current_user = Depends(auth.get_current_owner_user)
```

**Requiere:** Rol OWNER o SUPERUSER

---

#### 5. `get_current_superuser()`

Verifica que el usuario sea SUPERUSER.

```python
current_user = Depends(auth.get_current_superuser)
```

**Requiere:** Rol SUPERUSER (exclusivo)

---

#### 6. `verify_user_company_access(current_user, company_id)`

Verifica que el usuario tenga acceso a una empresa específica.

```python
auth.verify_user_company_access(current_user, company_id)
```

**Comportamiento:**

- **SUPERUSER**: ✅ Acceso a cualquier empresa
- **Otros roles**: ✅ Solo a su `company_id`

**Lanza:** `HTTPException 403` si no tiene acceso

---

#### 7. `verify_resource_access(current_user, resource_company_id, resource_name)`

Verifica acceso a un recurso específico de una empresa.

```python
auth.verify_resource_access(current_user, product.company_id, "producto")
```

**Comportamiento:**

- **SUPERUSER**: ✅ Acceso a cualquier recurso
- **Otros roles**: ✅ Solo recursos de su empresa

---

#### 8. `is_superuser(user)`

Verifica si un usuario es SUPERUSER (función helper).

```python
if auth.is_superuser(current_user):
    # Lógica especial para SUPERUSER
```

---

## 🔌 Uso en Endpoints

### Ejemplo 1: Endpoint Solo para SUPERUSER

```python
@app.post("/subscription-plans/")
def create_subscription_plan(
    plan: schemas.SubscriptionPlanCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_superuser),
):
    """Solo SUPERUSER puede crear planes"""
    return crud_companies.create_subscription_plan(db=db, plan=plan)
```

---

### Ejemplo 2: Endpoint para ADMIN/OWNER/SUPERUSER

```python
@app.put("/companies/{company_id}")
def update_company(
    company_id: int,
    company_update: schemas.CompanyUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """ADMIN, OWNER o SUPERUSER pueden actualizar"""
    auth.verify_user_company_access(current_user, company_id)
    return crud_companies.update_company(db, company_id, company_update)
```

---

### Ejemplo 3: Endpoint con Verificación de Empresa

```python
@app.get("/companies/{company_id}/products")
def read_company_products(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Cualquier usuario autenticado puede ver productos de su empresa"""
    # SUPERUSER ve cualquier empresa, otros solo la suya
    auth.verify_user_company_access(current_user, company_id)

    return crud_products.get_products_by_company(db, company_id=company_id)
```

---

### Ejemplo 4: Endpoint con Verificación de Recurso

```python
@app.delete("/companies/{company_id}/products/{product_id}")
def delete_product(
    company_id: int,
    product_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Solo ADMIN, OWNER o SUPERUSER pueden eliminar"""
    product = crud_products.get_product(db, product_id)
    if not product:
        raise HTTPException(404, "Producto no encontrado")

    # Verificar que el producto pertenece a la empresa
    auth.verify_resource_access(current_user, product.company_id, "producto")

    return crud_products.delete_product(db, product_id)
```

---

## 💡 Ejemplos de Casos de Uso

### Caso 1: SUPERUSER Gestiona Múltiples Empresas

```bash
# Login como SUPERUSER
curl -X POST "http://localhost:8000/auth/login" \
  -d "username=superadmin&password=SuperAdmin2024!"

# Ver TODAS las empresas (solo SUPERUSER puede)
curl -X GET "http://localhost:8000/companies/" \
  -H "Authorization: Bearer {token}"

# Ver productos de cualquier empresa
curl -X GET "http://localhost:8000/companies/1/products" \
  -H "Authorization: Bearer {token}"

curl -X GET "http://localhost:8000/companies/2/products" \
  -H "Authorization: Bearer {token}"

# Crear un nuevo plan de suscripción (solo SUPERUSER)
curl -X POST "http://localhost:8000/subscription-plans/" \
  -H "Authorization: Bearer {token}" \
  -d '{"name": "Enterprise", ...}'
```

---

### Caso 2: OWNER Gestiona Su Empresa

```bash
# Login como OWNER
curl -X POST "http://localhost:8000/auth/login" \
  -d "username=owner&password=pass123"

# Ver usuarios de su empresa
curl -X GET "http://localhost:8000/companies/1/users" \
  -H "Authorization: Bearer {token}"

# Crear un ADMIN en su empresa
curl -X POST "http://localhost:8000/users/" \
  -H "Authorization: Bearer {token}" \
  -d '{"username": "admin1", "company_id": 1, "role": "ADMIN", ...}'

# ❌ ERROR: No puede ver otra empresa
curl -X GET "http://localhost:8000/companies/2/products" \
  -H "Authorization: Bearer {token}"
# Respuesta: 403 Forbidden - "No tienes acceso a esta empresa"
```

---

### Caso 3: EMPLOYEE Realiza Operaciones Diarias

```bash
# Login como EMPLOYEE
curl -X POST "http://localhost:8000/auth/login" \
  -d "username=empleado&password=pass123"

# Crear una venta
curl -X POST "http://localhost:8000/companies/1/sales" \
  -H "Authorization: Bearer {token}" \
  -d '{"customer_id": 5, "status": "PENDIENTE"}'

# Agregar productos a la venta
curl -X POST "http://localhost:8000/companies/1/sales/1/items" \
  -H "Authorization: Bearer {token}" \
  -d '{"product_id": 10, "quantity": 2}'

# ❌ ERROR: No puede eliminar la venta
curl -X DELETE "http://localhost:8000/companies/1/sales/1" \
  -H "Authorization: Bearer {token}"
# Respuesta: 403 Forbidden - "No tienes permisos suficientes"
```

---

## 🚀 Inicializar SUPERADMIN

### Script de Inicialización

```bash
# Ejecutar script para crear SUPERADMIN
python scripts/init_superadmin.py
```

**Credenciales creadas:**

```
Username: superadmin
Password: SuperAdmin2024!
Email: superadmin@karat.com
Role: SUPERUSER
Company: NULL (sin empresa)
```

### ⚠️ Importante en Producción

1. **Cambiar la contraseña** inmediatamente
2. **Usar contraseña segura** (mínimo 16 caracteres, mezcla de caracteres)
3. **Habilitar 2FA** si es posible
4. **Limitar IPs** de acceso si es posible

---

## 📊 Resumen de Roles

| Rol       | Scope   | Puede Crear Empresas | Acceso Multi-Empresa | Company ID |
| --------- | ------- | -------------------- | -------------------- | ---------- |
| SUPERUSER | Global  | ✅                   | ✅ Todas             | NULL       |
| OWNER     | Empresa | ❌                   | ❌ Solo la suya      | Asignado   |
| ADMIN     | Empresa | ❌                   | ❌ Solo la suya      | Asignado   |
| EMPLOYEE  | Empresa | ❌                   | ❌ Solo la suya      | Asignado   |

---

## 🔗 Referencias

- **Código de autenticación**: `app/core/auth.py`
- **Modelos de usuario**: `app/models/user.py`
- **Endpoints principales**: `app/main.py`
- **Script SUPERADMIN**: `scripts/init_superadmin.py`

---

**Última actualización:** Octubre 2024
**Versión:** 1.0
