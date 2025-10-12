# 🔐 Documentación de Autenticación JWT - Karat API

## Resumen

Se ha implementado un sistema completo de autenticación JWT (JSON Web Token) en la API de Karat, incluyendo registro, inicio de sesión, protección de rutas y control de permisos por roles.

---

## 📁 Archivos Modificados/Creados

### Nuevos Archivos:
1. **`auth.py`** - Módulo de autenticación con funciones JWT
2. **`AUTH_DOCUMENTATION.md`** - Este archivo

### Archivos Modificados:
1. **`schemas.py`** - Agregados esquemas de autenticación
2. **`main.py`** - Agregados endpoints de autenticación y protección de rutas
3. **`config.py`** - Ya tenía configuración JWT (SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES)
4. **`requirements.txt`** - Ya tenía las dependencias necesarias

---

## 🔑 Endpoints de Autenticación

### 1. **POST /auth/login**
Iniciar sesión con credenciales de usuario.

**Request Body (Form Data):**
```
username: string (requerido)
password: string (requerido)
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errores:**
- `401`: Usuario o contraseña incorrectos
- `400`: Usuario inactivo

### 2. **POST /auth/register**
Registrar un nuevo usuario (sin autenticación requerida).

**Request Body (JSON):**
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "nombre": "John",
  "apellido": "Doe",
  "password": "securePassword123"
}
```

**Response (201):**
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "nombre": "John",
  "apellido": "Doe",
  "is_active": true,
  "company_id": null,
  "role": "employee",
  "created_at": "2025-10-12T10:30:00Z",
  "updated_at": null
}
```

**Errores:**
- `400`: El username ya está registrado
- `400`: El email ya está registrado

### 3. **GET /auth/me**
Obtener información del usuario actual (requiere autenticación).

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "nombre": "John",
  "apellido": "Doe",
  "is_active": true,
  "company_id": 1,
  "role": "admin",
  "created_at": "2025-10-12T10:30:00Z",
  "updated_at": null
}
```

**Errores:**
- `401`: Token inválido o expirado
- `400`: Usuario inactivo

---

## 🔒 Sistema de Protección de Rutas

Se han implementado **4 niveles de dependencias** de autenticación:

### 1. **`get_current_user`**
- Obtiene el usuario del token JWT
- Verifica que el token sea válido
- Verifica que el usuario exista

### 2. **`get_current_active_user`**
- Incluye validaciones de `get_current_user`
- Verifica que el usuario esté activo (`is_active = True`)

### 3. **`get_current_admin_user`**
- Incluye validaciones de `get_current_active_user`
- Verifica que el usuario sea **Admin** o **Owner**

### 4. **`get_current_owner_user`**
- Incluye validaciones de `get_current_active_user`
- Verifica que el usuario sea **Owner** (máximo nivel)

---

## 🛡️ Endpoints Protegidos

### **Endpoints de Usuarios**

| Endpoint | Método | Nivel de Protección |
|----------|--------|---------------------|
| `/users/` | POST | Admin/Owner |
| `/users/` | GET | Usuario Activo |
| `/users/{user_id}` | GET | Usuario Activo |
| `/users/{user_id}` | PUT | Usuario Activo (solo el mismo o Admin) |
| `/users/{user_id}` | DELETE | Admin/Owner |
| `/companies/{company_id}/users` | GET | Usuario Activo |

### **Endpoints de Empresas**

| Endpoint | Método | Nivel de Protección |
|----------|--------|---------------------|
| `/companies/` | POST | Usuario Activo |
| `/companies/` | GET | Usuario Activo |
| `/companies/{company_id}` | GET | Usuario Activo |
| `/companies/{company_id}` | PUT | Admin/Owner |
| `/companies/{company_id}` | DELETE | Owner |

### **Endpoints de Planes de Suscripción**

| Endpoint | Método | Nivel de Protección |
|----------|--------|---------------------|
| `/subscription-plans/` | POST | Admin/Owner |
| `/subscription-plans/` | GET | ❌ Sin protección |
| `/subscription-plans/{plan_id}` | GET | ❌ Sin protección |
| `/subscription-plans/type/{plan_type}` | GET | ❌ Sin protección |

> **Nota:** Los endpoints GET de planes no están protegidos para permitir que usuarios no autenticados vean los planes disponibles (útil para páginas de precios).

### **Endpoints Públicos (Sin Autenticación)**

- `GET /` - Bienvenida
- `GET /health` - Health check
- `POST /auth/login` - Iniciar sesión
- `POST /auth/register` - Registrarse
- `GET /subscription-plans/` - Ver planes
- `GET /subscription-plans/{plan_id}` - Ver plan específico
- `GET /subscription-plans/type/{plan_type}` - Ver plan por tipo

---

## 🔧 Cómo Usar la Autenticación

### **1. Desde Swagger UI (http://localhost:8000/docs)**

1. Ve a `/auth/login` y ejecuta con tus credenciales
2. Copia el `access_token` de la respuesta
3. Haz clic en el botón "Authorize" 🔓 (arriba a la derecha)
4. Ingresa: `Bearer <tu_token_aqui>`
5. Ahora puedes acceder a endpoints protegidos

### **2. Desde código JavaScript/TypeScript**

```javascript
// Login
const loginResponse = await fetch('http://localhost:8000/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/x-www-form-urlencoded',
  },
  body: 'username=johndoe&password=securePass123'
});

const { access_token } = await loginResponse.json();

// Usar el token en requests protegidos
const usersResponse = await fetch('http://localhost:8000/users/', {
  headers: {
    'Authorization': `Bearer ${access_token}`
  }
});
```

### **3. Desde Python (requests)**

```python
import requests

# Login
login_data = {
    "username": "johndoe",
    "password": "securePass123"
}
response = requests.post(
    "http://localhost:8000/auth/login",
    data=login_data
)
token = response.json()["access_token"]

# Usar el token
headers = {"Authorization": f"Bearer {token}"}
users_response = requests.get(
    "http://localhost:8000/users/",
    headers=headers
)
```

### **4. Desde cURL**

```bash
# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=johndoe&password=securePass123"

# Usar el token
curl -X GET "http://localhost:8000/users/" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

## 🎭 Sistema de Roles

El sistema tiene **3 roles** de usuario definidos en `models.py`:

### **1. EMPLOYEE (Empleado)**
- Rol por defecto al registrarse
- Acceso básico a lectura de información
- Puede actualizar su propio perfil
- No puede crear, modificar o eliminar otros usuarios

### **2. ADMIN (Administrador)**
- Puede crear, leer, actualizar usuarios
- Puede eliminar usuarios
- Puede gestionar empresas (crear, leer, actualizar)
- Puede crear y gestionar planes de suscripción
- No puede eliminar empresas (solo Owner)

### **3. OWNER (Dueño)**
- Todos los permisos de Admin
- Puede eliminar empresas
- Máximo nivel de permisos

---

## ⚙️ Configuración

Las siguientes variables de entorno se usan en `config.py`:

```python
SECRET_KEY = "tu_clave_secreta_muy_segura_aqui"  # ⚠️ Cambiar en producción
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Tokens expiran en 30 minutos
```

> **⚠️ IMPORTANTE:** En producción, usar una SECRET_KEY fuerte y única. Puedes generar una con:
> ```python
> import secrets
> print(secrets.token_urlsafe(32))
> ```

---

## 🔐 Seguridad Implementada

✅ **Contraseñas hasheadas** con bcrypt
✅ **Tokens JWT** con expiración configurable
✅ **Verificación de usuario activo** antes de permitir acceso
✅ **Control de permisos por rol** (Employee, Admin, Owner)
✅ **Validación de propiedad** (usuarios solo pueden modificar su propia info)
✅ **Headers CORS** configurados para desarrollo
✅ **Esquema OAuth2** estándar para compatibilidad

---

## 📝 Flujo de Autenticación

```
1. Usuario se registra:      POST /auth/register
                              ↓
2. Usuario inicia sesión:     POST /auth/login
                              ↓
3. Servidor genera JWT:       { access_token, token_type }
                              ↓
4. Cliente almacena token:    localStorage/sessionStorage
                              ↓
5. Cliente envía token:       Authorization: Bearer <token>
                              ↓
6. Servidor valida token:     auth.get_current_user()
                              ↓
7. Servidor verifica permisos: get_current_admin_user(), etc.
                              ↓
8. Servidor responde:         200 OK o 401/403 Error
```

---

## 🧪 Testing de la API

### **Crear un usuario de prueba:**

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "nombre": "Test",
    "apellido": "User",
    "password": "test123"
  }'
```

### **Iniciar sesión:**

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=test123"
```

### **Obtener información del usuario actual:**

```bash
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer <tu_token_aqui>"
```

---

## 🚀 Próximos Pasos Sugeridos

1. **Refresh Tokens** - Implementar tokens de refresco para no tener que hacer login constantemente
2. **Recuperación de contraseña** - Endpoint para restablecer contraseña por email
3. **Verificación de email** - Enviar email de confirmación al registrarse
4. **Rate Limiting** - Limitar intentos de login para prevenir ataques de fuerza bruta
5. **Logout/Blacklist** - Sistema de invalidación de tokens antes de expiración
6. **MFA/2FA** - Autenticación de dos factores para mayor seguridad
7. **Auditoría** - Logs de actividades de usuario (login, cambios, etc.)

---

## 📚 Referencias

- FastAPI Security: https://fastapi.tiangolo.com/tutorial/security/
- JWT.io: https://jwt.io/
- OAuth2 Password Flow: https://oauth.net/2/grant-types/password/
- Passlib Documentation: https://passlib.readthedocs.io/

---

**Implementado el:** 12 de Octubre, 2025
**Versión de la API:** 1.0.0

