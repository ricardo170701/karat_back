# 🚀 Guía Rápida - Karat API

## Inicio Rápido en 5 Pasos

### 1️⃣ Instalar Dependencias

```bash
# Activar el entorno virtual
.\venv\Scripts\activate

# Verificar que las dependencias estén instaladas
pip install -r requirements.txt
```

### 2️⃣ Iniciar el Servidor

```bash
uvicorn main:app --reload
```

El servidor estará disponible en: **http://localhost:8000**

### 3️⃣ Ver la Documentación Interactiva

Abre en tu navegador: **http://localhost:8000/docs**

### 4️⃣ Probar la Autenticación

#### Opción A: Desde Swagger UI (Recomendado)

1. Ve a http://localhost:8000/docs
2. Haz clic en **POST /auth/register**
3. Haz clic en "Try it out"
4. Ingresa los datos:
   ```json
   {
     "username": "admin",
     "email": "admin@karat.com",
     "nombre": "Admin",
     "apellido": "Karat",
     "password": "admin123"
   }
   ```
5. Ejecuta y copia el ID del usuario creado

6. Ve a **POST /auth/login**
7. Ingresa:
   - username: `admin`
   - password: `admin123`
8. Ejecuta y copia el `access_token`

9. Haz clic en el botón **🔓 Authorize** (arriba a la derecha)
10. Ingresa: `Bearer <tu_token_aqui>` (reemplaza con tu token)
11. Haz clic en "Authorize" y luego "Close"

12. ¡Ahora puedes probar todos los endpoints protegidos! 🎉

#### Opción B: Script de Prueba Automatizado

```bash
# Asegúrate de que el servidor esté corriendo
python test_auth.py
```

Este script probará automáticamente:

- ✅ Registro de usuario
- ✅ Login y obtención de token
- ✅ Acceso a endpoints protegidos
- ✅ Verificación de permisos

### 5️⃣ Primeros Pasos con la API

#### Crear un Plan de Suscripción (Requiere Admin)

Para poder crear empresas, primero necesitas al menos un plan de suscripción.

**Opción 1: Ejecutar script de inicialización**

```bash
python init_subscription_plans.py
```

**Opción 2: Desde Swagger UI**

1. Ve a **POST /subscription-plans/**
2. Asegúrate de estar autenticado como admin
3. Crear plan FREE:
   ```json
   {
     "name": "Plan Gratuito",
     "plan_type": "FREE",
     "description": "Plan básico gratuito",
     "price": 0,
     "max_users": 3,
     "max_projects": 5,
     "storage_gb": 1,
     "is_active": true,
     "features": [
       {
         "feature_name": "Gestión básica de inventario",
         "feature_description": "Hasta 50 productos",
         "is_included": true,
         "limit_value": 50
       }
     ]
   }
   ```

#### Crear una Empresa

1. Ve a **POST /companies/**
2. Ingresa:
   ```json
   {
     "name": "Mi Empresa SRL",
     "description": "Mi primera empresa",
     "email": "contacto@miempresa.com",
     "phone": "+1234567890",
     "address": "Calle Principal 123",
     "website": "https://miempresa.com",
     "subscription_plan_id": 1
   }
   ```

#### Crear Usuario para la Empresa

1. Ve a **POST /users/** (requiere permisos de Admin)
2. Ingresa:
   ```json
   {
     "username": "empleado1",
     "email": "empleado@miempresa.com",
     "nombre": "Juan",
     "apellido": "Pérez",
     "password": "empleado123",
     "company_id": 1,
     "role": "employee",
     "is_active": true
   }
   ```

---

## 🎯 Flujos Comunes

### Flujo 1: Registro y Login de Usuario

```bash
# 1. Registrar usuario
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","email":"user1@test.com","nombre":"User","apellido":"One","password":"pass123"}'

# 2. Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user1&password=pass123"

# 3. Guardar el token y usarlo
TOKEN="<tu_token_aqui>"

# 4. Ver mi perfil
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer $TOKEN"
```

### Flujo 2: Crear Empresa con Plan

```bash
# 1. Autenticarse como admin (obtener token)
# ...

# 2. Crear plan de suscripción
curl -X POST "http://localhost:8000/subscription-plans/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name":"Plan PRO",
    "plan_type":"PRO",
    "price":99.99,
    "max_users":50,
    "features":[]
  }'

# 3. Crear empresa
curl -X POST "http://localhost:8000/companies/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name":"Tech Corp",
    "email":"info@techcorp.com",
    "subscription_plan_id":1
  }'
```

### Flujo 3: Gestión de Usuarios de Empresa

```bash
# 1. Ver usuarios de una empresa
curl -X GET "http://localhost:8000/companies/1/users" \
  -H "Authorization: Bearer $TOKEN"

# 2. Actualizar mi perfil
curl -X PUT "http://localhost:8000/users/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Juan Carlos"}'
```

---

## 🔍 Explorar la API

### Endpoints Públicos (Sin autenticación)

- `GET /` - Mensaje de bienvenida
- `GET /health` - Estado del servidor
- `POST /auth/register` - Registrarse
- `POST /auth/login` - Iniciar sesión
- `GET /subscription-plans/` - Ver planes disponibles

### Endpoints Protegidos (Con autenticación)

- `GET /auth/me` - Mi perfil
- `GET /users/` - Lista de usuarios
- `GET /companies/` - Lista de empresas
- `POST /companies/` - Crear empresa
- Y muchos más...

---

## 📊 Estructura de Datos

### Usuario

```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "nombre": "John",
  "apellido": "Doe",
  "is_active": true,
  "company_id": 1,
  "role": "employee",
  "created_at": "2025-10-12T10:30:00Z"
}
```

### Empresa

```json
{
  "id": 1,
  "name": "Tech Corp",
  "email": "info@techcorp.com",
  "subscription_plan_id": 1,
  "is_active": true,
  "created_at": "2025-10-12T10:30:00Z"
}
```

### Plan de Suscripción

```json
{
  "id": 1,
  "name": "Plan PRO",
  "plan_type": "PRO",
  "price": 99.99,
  "max_users": 50,
  "max_projects": 100,
  "storage_gb": 50,
  "is_active": true,
  "features": []
}
```

---

## ❓ Solución de Problemas

### Error: "Could not validate credentials"

- Verifica que el token no haya expirado (30 minutos)
- Asegúrate de incluir "Bearer " antes del token
- Haz login nuevamente para obtener un token fresco

### Error: "No tienes permisos suficientes"

- Tu usuario no tiene el rol necesario (Admin/Owner)
- Solo Admin/Owner pueden crear usuarios, planes, etc.

### Error: "El username ya está registrado"

- Usa un username diferente
- O haz login con ese username si ya te registraste antes

### El servidor no arranca

```bash
# Verifica que el entorno virtual esté activado
.\venv\Scripts\activate

# Instala las dependencias
pip install -r requirements.txt

# Verifica que el puerto 8000 esté libre
netstat -ano | findstr :8000
```

---

## 📚 Recursos Adicionales

- **Documentación Swagger:** http://localhost:8000/docs
- **Documentación ReDoc:** http://localhost:8000/redoc
- **Documentación de Autenticación:** Ver `AUTH_DOCUMENTATION.md`
- **README Principal:** Ver `README.md`

---

## 🎓 Siguiente Nivel

Una vez que domines lo básico, puedes:

1. **Explorar roles avanzados:** Probar permisos de ADMIN y OWNER
2. **Gestionar planes:** Crear diferentes planes con características
3. **Asignar usuarios a empresas:** Organizar tu estructura organizacional
4. **Integrar con frontend:** Conectar con React, Vue, Angular, etc.
5. **Migrar a PostgreSQL:** Ver `POSTGRESQL_SETUP.md`

---

**¡Listo para empezar! 🚀**
