# 🚀 Karat API - Setup para Desarrollador Frontend

## 📋 Requisitos

- **Docker Desktop** instalado ([descargar aquí](https://www.docker.com/products/docker-desktop))
- Eso es todo. No necesitas Python, PostgreSQL, ni nada más.

---

## ⚡ Inicio Rápido (2 Comandos)

### **Primera vez:**

```bash
# 1. Descargar la imagen del backend desde Docker Hub
docker-compose -f docker-compose.frontend.yml pull

# 2. Iniciar servicios (API + Base de Datos)
# Se inicializa TODO automáticamente (países, planes, usuario admin)
docker-compose -f docker-compose.frontend.yml up -d

# 3. Esperar ~60 segundos para que inicialice todo
# Ver logs para confirmar:
docker-compose -f docker-compose.frontend.yml logs -f api
```

**¡Eso es todo!** La primera vez tarda ~60 segundos porque inicializa:

- ✅ Migraciones de base de datos
- ✅ 10 países con tipos de documento
- ✅ 3 planes de suscripción
- ✅ SUPERADMIN con acceso total al sistema
- ✅ 5 empresas demo con diferentes características
- ✅ 20 clientes demo de diferentes países

### **Días siguientes:**

```bash
# Iniciar el backend
docker-compose -f docker-compose.frontend.yml up -d

# Detener cuando termines
docker-compose -f docker-compose.frontend.yml down
```

---

## ✅ ¡Backend Corriendo!

- **API:** http://localhost:8000
- **Documentación Interactiva (Swagger):** http://localhost:8000/docs
- **Documentación Alternativa (ReDoc):** http://localhost:8000/redoc

### **🔑 Credenciales del SUPERADMIN:**

```
Username: superadmin
Password: SuperAdmin2024!
Email: superadmin@karat.com
Role: SUPERUSER
Company: Ninguna (acceso a TODAS las empresas)
```

**El SUPERADMIN puede:**

- ✅ Crear empresas
- ✅ Crear usuarios de cualquier tipo (OWNER, ADMIN, EMPLOYEE)
- ✅ Ver y modificar datos de cualquier empresa
- ✅ Gestionar planes de suscripción
- ✅ Acceso total al sistema

Usa estas credenciales para hacer login y crear tu primera empresa + usuarios.

---

## 📡 Consumir la API desde tu Frontend

### **Ejemplo con Fetch (JavaScript/React):**

```javascript
const API_URL = "http://localhost:8000";

// 1. Login
async function login(username, password) {
  const formData = new URLSearchParams();
  formData.append("username", username);
  formData.append("password", password);

  const response = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: formData,
  });

  const data = await response.json();
  return data.access_token;
}

// 2. Usar el token para llamadas autenticadas
async function getDailyReport(companyId, token) {
  const response = await fetch(
    `${API_URL}/companies/${companyId}/reports/daily`,
    {
      headers: { Authorization: `Bearer ${token}` },
    }
  );

  return await response.json();
}

// 3. Ejemplo de uso
const token = await login("usuario", "contraseña");
const report = await getDailyReport(1, token);
console.log(report);
```

### **Ejemplo con Axios:**

```javascript
import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000",
});

// Interceptor para agregar el token automáticamente
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Uso
const { data } = await api.post("/auth/login", {
  username: "user",
  password: "pass",
});

localStorage.setItem("token", data.access_token);

// Ahora todas las llamadas llevarán el token automáticamente
const report = await api.get("/companies/1/reports/daily");
```

---

## 🛠️ Comandos Útiles

### **Ver logs del backend:**

```bash
docker-compose -f docker-compose.frontend.yml logs -f api
```

### **Reiniciar el backend:**

```bash
docker-compose -f docker-compose.frontend.yml restart api
```

### **Ver qué está corriendo:**

```bash
docker-compose -f docker-compose.frontend.yml ps
```

### **Conectar a la base de datos (opcional):**

```bash
docker-compose -f docker-compose.frontend.yml exec postgres psql -U karat_user -d karat_db
```

### **Actualizar a nueva versión del backend:**

Cuando Ricardo suba cambios:

```bash
docker-compose -f docker-compose.frontend.yml pull
docker-compose -f docker-compose.frontend.yml up -d --force-recreate
```

---

## 🏢 Crear tu Primera Empresa y Usuarios

Después del primer login con el SUPERADMIN, sigue estos pasos:

### **1. Crear una Empresa:**

```javascript
POST http://localhost:8000/companies/
{
  "name": "Mi Empresa",
  "description": "Descripción de mi empresa",
  "email": "contacto@miempresa.com",
  "phone": "+58412000000",
  "address": "Dirección de la empresa",
  "subscription_plan_id": 1  // 1=FREE, 2=ESENCIAL, 3=PRO
}
```

### **2. Crear un Usuario OWNER para esa Empresa:**

```javascript
POST http://localhost:8000/users/
{
  "username": "owner1",
  "email": "owner@miempresa.com",
  "nombre": "Juan",
  "apellido": "Pérez",
  "password": "pass123",
  "company_id": 1,  // ID de la empresa creada
  "role": "OWNER"
}
```

### **3. Crear Usuarios ADMIN o EMPLOYEE:**

```javascript
POST http://localhost:8000/users/
{
  "username": "empleado1",
  "email": "empleado@miempresa.com",
  "nombre": "María",
  "apellido": "García",
  "password": "pass123",
  "company_id": 1,
  "role": "EMPLOYEE"  // o "ADMIN"
}
```

**Nota:** Usa **Swagger UI** (http://localhost:8000/docs) para hacer esto visualmente.

---

## 🏢 Empresas Demo Disponibles

El sistema crea automáticamente 5 empresas de prueba:

| ID  | Empresa                   | Sector           | Plan     |
| --- | ------------------------- | ---------------- | -------- |
| 2   | Arepera La Catira         | Restaurante      | FREE     |
| 3   | TechStore Venezuela       | Tecnología       | ESENCIAL |
| 4   | Farmacia Salud Total      | Salud / Farmacia | PRO      |
| 5   | Boutique Elegancia        | Moda / Retail    | ESENCIAL |
| 6   | AutoRepuestos El Mecánico | Automotriz       | FREE     |

Puedes usar estas empresas para pruebas creando usuarios para cada una con el SUPERADMIN.

---

## 📊 Endpoints Principales

### **Autenticación:**

- `POST /auth/register` - Registrar usuario
- `POST /auth/login` - Iniciar sesión
- `GET /auth/me` - Usuario actual (requiere token)

### **Empresas:**

- `GET /companies/` - Listar empresas
- `POST /companies/` - Crear empresa
- `GET /companies/{id}` - Obtener empresa

### **Productos:**

- `GET /products/` - Catálogo de productos
- `GET /companies/{id}/products` - Productos de empresa

### **Clientes:**

- `GET /customers/` - Catálogo de clientes
- `POST /customers/` - Crear cliente
- `GET /companies/{id}/customers` - Clientes de empresa

### **Ventas:**

- `POST /companies/{id}/sales` - Crear venta
- `GET /companies/{id}/sales` - Listar ventas
- `POST /companies/{id}/sales/{id}/items` - Agregar producto
- `POST /companies/{id}/sales/{id}/complete` - Completar venta

### **Reportes:**

- `GET /companies/{id}/reports/daily` - Reporte diario
- `GET /companies/{id}/reports/dashboard` - Dashboard
- `GET /companies/{id}/reports/products` - Top productos
- `GET /companies/{id}/reports/customers` - Mejores clientes

**Ver documentación completa:** http://localhost:8000/docs

---

## 🐛 Troubleshooting

### **Error: "port is already allocated"**

```bash
# Detener cualquier servicio que use el puerto 8000
docker-compose -f docker-compose.frontend.yml down

# O cambiar el puerto en docker-compose.frontend.yml:
ports:
  - "8080:8000"  # Ahora será http://localhost:8080
```

### **Error: "no such image"**

```bash
# Descargar la imagen de nuevo
docker-compose -f docker-compose.frontend.yml pull
```

### **Error: "connection refused"**

```bash
# Esperar a que PostgreSQL esté listo
docker-compose -f docker-compose.frontend.yml logs postgres

# Reiniciar
docker-compose -f docker-compose.frontend.yml restart api
```

### **Limpiar todo y empezar de cero:**

```bash
# CUIDADO: Borra todos los datos
docker-compose -f docker-compose.frontend.yml down -v
docker-compose -f docker-compose.frontend.yml pull
docker-compose -f docker-compose.frontend.yml up -d
# Volver a inicializar datos
```

---

## 💡 Tips

1. **Swagger UI** (http://localhost:8000/docs) es tu mejor amigo para:

   - Ver todos los endpoints
   - Probar la API directamente
   - Ver ejemplos de request/response

2. **Los logs** son útiles para debug:

   ```bash
   docker-compose -f docker-compose.frontend.yml logs -f api
   ```

3. **Hot reload**: El backend se actualiza automáticamente cuando Ricardo suba cambios

---

## 📞 Soporte

- **Documentación API:** http://localhost:8000/docs
- **Imagen en Docker Hub:** https://hub.docker.com/r/ricardo170701/karat-api
- **Contacto:** Ricardo Mardelli

---

**¡Listo para desarrollar el frontend! 🎨✨**
