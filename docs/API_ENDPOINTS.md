# 📋 Documentación Completa de Endpoints - Karat API

## Índice

1. [Autenticación](#autenticación)
2. [Usuarios](#usuarios)
3. [Empresas](#empresas)
4. [Planes de Suscripción](#planes-de-suscripción)
5. [Características de Planes](#características-de-planes)

---

## 🔐 Autenticación

### POST /auth/register

**Descripción:** Registrar un nuevo usuario  
**Autenticación:** ❌ No requerida  
**Body:**

```json
{
  "username": "string",
  "email": "user@example.com",
  "nombre": "string",
  "apellido": "string",
  "password": "string"
}
```

**Respuesta:** 201 Created

```json
{
  "id": 1,
  "username": "string",
  "email": "user@example.com",
  "nombre": "string",
  "apellido": "string",
  "is_active": true,
  "company_id": null,
  "role": "employee",
  "created_at": "2025-10-12T10:00:00Z",
  "updated_at": null
}
```

### POST /auth/login

**Descripción:** Iniciar sesión y obtener token JWT  
**Autenticación:** ❌ No requerida  
**Content-Type:** application/x-www-form-urlencoded  
**Body (Form Data):**

```
username=string&password=string
```

**Respuesta:** 200 OK

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### GET /auth/me

**Descripción:** Obtener información del usuario autenticado  
**Autenticación:** ✅ Requerida (Usuario Activo)  
**Headers:**

```
Authorization: Bearer <token>
```

**Respuesta:** 200 OK

```json
{
  "id": 1,
  "username": "string",
  "email": "user@example.com",
  "nombre": "string",
  "apellido": "string",
  "is_active": true,
  "company_id": 1,
  "role": "employee",
  "created_at": "2025-10-12T10:00:00Z",
  "updated_at": null
}
```

---

## 👥 Usuarios

### POST /users/

**Descripción:** Crear un nuevo usuario  
**Autenticación:** ✅ Requerida (Admin/Owner)  
**Body:**

```json
{
  "username": "string",
  "email": "user@example.com",
  "nombre": "string",
  "apellido": "string",
  "password": "string",
  "company_id": 1,
  "role": "employee",
  "is_active": true
}
```

### GET /users/

**Descripción:** Listar todos los usuarios  
**Autenticación:** ✅ Requerida (Usuario Activo)  
**Query Params:**

- `skip`: int = 0
- `limit`: int = 100

### GET /users/{user_id}

**Descripción:** Obtener un usuario específico  
**Autenticación:** ✅ Requerida (Usuario Activo)

### PUT /users/{user_id}

**Descripción:** Actualizar un usuario  
**Autenticación:** ✅ Requerida (El mismo usuario o Admin/Owner)  
**Body:**

```json
{
  "username": "string",
  "email": "user@example.com",
  "nombre": "string",
  "apellido": "string",
  "is_active": true,
  "company_id": 1,
  "role": "employee"
}
```

### DELETE /users/{user_id}

**Descripción:** Eliminar un usuario  
**Autenticación:** ✅ Requerida (Admin/Owner)

---

## 🏢 Empresas

### POST /companies/

**Descripción:** Crear una nueva empresa  
**Autenticación:** ✅ Requerida (Usuario Activo)  
**Body:**

```json
{
  "name": "string",
  "description": "string",
  "email": "company@example.com",
  "phone": "string",
  "address": "string",
  "website": "string",
  "subscription_plan_id": 1
}
```

### GET /companies/

**Descripción:** Listar todas las empresas  
**Autenticación:** ✅ Requerida (Usuario Activo)  
**Query Params:**

- `skip`: int = 0
- `limit`: int = 100

### GET /companies/{company_id}

**Descripción:** Obtener una empresa con su plan y usuarios  
**Autenticación:** ✅ Requerida (Usuario Activo)  
**Respuesta:** Incluye información del plan de suscripción y lista de usuarios

### PUT /companies/{company_id}

**Descripción:** Actualizar una empresa  
**Autenticación:** ✅ Requerida (Admin/Owner)  
**Body:**

```json
{
  "name": "string",
  "description": "string",
  "email": "company@example.com",
  "phone": "string",
  "address": "string",
  "website": "string",
  "subscription_plan_id": 1,
  "is_active": true
}
```

### DELETE /companies/{company_id}

**Descripción:** Eliminar una empresa  
**Autenticación:** ✅ Requerida (Owner)  
**Nota:** Elimina en cascada todos los usuarios asociados

### GET /companies/{company_id}/users

**Descripción:** Obtener usuarios de una empresa específica  
**Autenticación:** ✅ Requerida (Usuario Activo)  
**Query Params:**

- `skip`: int = 0
- `limit`: int = 100

---

## 💼 Planes de Suscripción

### POST /subscription-plans/

**Descripción:** Crear un nuevo plan de suscripción  
**Autenticación:** ✅ Requerida (Admin/Owner)  
**Body:**

```json
{
  "name": "string",
  "plan_type": "FREE | ESENCIAL | PRO",
  "description": "string",
  "price": 0.0,
  "max_users": 10,
  "max_projects": 5,
  "storage_gb": 1,
  "is_active": true,
  "features": [
    {
      "feature_name": "string",
      "feature_description": "string",
      "is_included": true,
      "limit_value": 100
    }
  ]
}
```

### GET /subscription-plans/

**Descripción:** Listar todos los planes de suscripción  
**Autenticación:** ❌ No requerida  
**Query Params:**

- `skip`: int = 0
- `limit`: int = 100

### GET /subscription-plans/{plan_id}

**Descripción:** Obtener un plan específico con sus características  
**Autenticación:** ❌ No requerida

### GET /subscription-plans/type/{plan_type}

**Descripción:** Obtener un plan por su tipo (FREE, ESENCIAL, PRO)  
**Autenticación:** ❌ No requerida

### PUT /subscription-plans/{plan_id}

**Descripción:** Actualizar un plan de suscripción  
**Autenticación:** ✅ Requerida (Admin/Owner)  
**Body:**

```json
{
  "name": "string",
  "description": "string",
  "price": 99.99,
  "max_users": 100,
  "max_projects": 50,
  "storage_gb": 100,
  "is_active": true
}
```

### DELETE /subscription-plans/{plan_id}

**Descripción:** Eliminar un plan de suscripción  
**Autenticación:** ✅ Requerida (Admin/Owner)  
**Nota:** No se puede eliminar si hay empresas usando el plan

---

## ⭐ Características de Planes

### POST /subscription-plans/{plan_id}/features

**Descripción:** Agregar una característica a un plan  
**Autenticación:** ✅ Requerida (Admin/Owner)  
**Body:**

```json
{
  "feature_name": "string",
  "feature_description": "string",
  "is_included": true,
  "limit_value": 100
}
```

**Respuesta:** 201 Created

```json
{
  "id": 1,
  "plan_id": 1,
  "feature_name": "string",
  "feature_description": "string",
  "is_included": true,
  "limit_value": 100,
  "created_at": "2025-10-12T10:00:00Z"
}
```

### GET /subscription-plans/{plan_id}/features

**Descripción:** Listar todas las características de un plan  
**Autenticación:** ❌ No requerida  
**Respuesta:** Array de características

### GET /subscription-plans/{plan_id}/features/{feature_id}

**Descripción:** Obtener una característica específica  
**Autenticación:** ❌ No requerida  
**Respuesta:** Objeto con los detalles de la característica

### PUT /subscription-plans/{plan_id}/features/{feature_id}

**Descripción:** Actualizar una característica  
**Autenticación:** ✅ Requerida (Admin/Owner)  
**Body:**

```json
{
  "feature_name": "string",
  "feature_description": "string",
  "is_included": true,
  "limit_value": 100
}
```

### DELETE /subscription-plans/{plan_id}/features/{feature_id}

**Descripción:** Eliminar una característica  
**Autenticación:** ✅ Requerida (Admin/Owner)  
**Respuesta:** 200 OK

```json
{
  "message": "Característica eliminada exitosamente"
}
```

---

## 📊 Resumen de Endpoints

### Total: 33 Endpoints

| Categoría     | Total | Públicos | Protegidos |
| ------------- | ----- | -------- | ---------- |
| Autenticación | 3     | 2        | 1          |
| Usuarios      | 6     | 0        | 6          |
| Empresas      | 6     | 0        | 6          |
| Planes        | 6     | 3        | 3          |
| Features      | 5     | 2        | 3          |

### Niveles de Protección

- 🟢 **Público:** 7 endpoints (21%)
- 🔵 **Usuario Activo:** 11 endpoints (33%)
- 🟡 **Admin/Owner:** 14 endpoints (42%)
- 🔴 **Owner:** 1 endpoint (3%)

---

## 🔑 Códigos de Respuesta HTTP

| Código | Descripción                                |
| ------ | ------------------------------------------ |
| 200    | OK - Operación exitosa                     |
| 201    | Created - Recurso creado exitosamente      |
| 400    | Bad Request - Error en los datos enviados  |
| 401    | Unauthorized - Token inválido o ausente    |
| 403    | Forbidden - Sin permisos suficientes       |
| 404    | Not Found - Recurso no encontrado          |
| 500    | Internal Server Error - Error del servidor |

---

## 📝 Notas Importantes

1. **Tokens JWT:** Expiran en 30 minutos por defecto
2. **Formato de Authorization:** `Bearer <token>`
3. **Content-Type:**
   - Login: `application/x-www-form-urlencoded`
   - Otros: `application/json`
4. **Paginación:** Usar `skip` y `limit` en endpoints de listado
5. **Eliminación en Cascada:**
   - Al eliminar una empresa, se eliminan sus usuarios
   - Al eliminar un plan, se eliminan sus características
6. **Validaciones:**
   - No se puede eliminar un plan si tiene empresas asociadas
   - No se puede duplicar emails de usuarios o empresas
   - No se puede duplicar usernames

---

## 🧪 Probar la API

### Swagger UI (Recomendado)

```
http://localhost:8000/docs
```

### ReDoc

```
http://localhost:8000/redoc
```

### Script de Prueba

```bash
python test_plans_features.py
python test_auth.py
```

---

**Versión:** 1.0.0  
**Última actualización:** 12 de Octubre, 2025
