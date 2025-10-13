# 👥 Documentación del Sistema de Clientes - Karat API

## 📊 Resumen

Sistema completo de gestión de clientes con arquitectura de **catálogo maestro compartido** + **información específica por empresa**.

---

## 🏗️ Arquitectura

### Tabla 1: `customers` (Catálogo Maestro)

**Base de datos compartida entre TODAS las empresas**

| Campo       | Tipo         | Descripción                  |
| ----------- | ------------ | ---------------------------- |
| id          | Integer      | ID único del cliente         |
| name        | String(200)  | Nombre completo ⭐           |
| email       | String(100)  | Email (único, opcional)      |
| phone       | String(20)   | Teléfono (indexado)          |
| document_id | String(50)   | DNI/RUT/Pasaporte (indexado) |
| address     | Text         | Dirección                    |
| notes       | Text         | Notas generales              |
| is_active   | Boolean      | Cliente activo               |
| created_by  | FK(users.id) | Usuario que lo creó          |
| created_at  | DateTime     | Fecha de creación            |
| updated_at  | DateTime     | Última actualización         |

### Tabla 2: `company_customers` (Info Específica)

**Relación cliente-empresa con datos particulares**

| Campo                   | Tipo             | Descripción                  |
| ----------------------- | ---------------- | ---------------------------- |
| id                      | Integer          | ID único                     |
| **customer_id**         | FK(customers.id) | Cliente ⭐                   |
| **company_id**          | FK(companies.id) | Empresa ⭐                   |
| internal_code           | String(50)       | Código interno de la empresa |
| notes                   | Text             | Notas privadas               |
| credit_limit            | Float            | Límite de crédito            |
| discount_percentage     | Float            | Descuento especial (%)       |
| is_vip                  | Boolean          | Cliente VIP                  |
| is_active               | Boolean          | Activo en esta empresa       |
| blocked                 | Boolean          | Bloqueado                    |
| blocked_reason          | Text             | Razón del bloqueo            |
| **first_purchase_date** | DateTime         | Primera compra               |
| **last_purchase_date**  | DateTime         | Última compra                |
| **total_purchases**     | Integer          | Cantidad de compras          |
| **total_spent**         | Float            | Total gastado                |
| created_at              | DateTime         | Fecha de asociación          |
| updated_at              | DateTime         | Última actualización         |

**Restricción Única:** Un cliente solo puede tener **UN registro por empresa**

```sql
UNIQUE (customer_id, company_id)
```

---

## 🔄 Flujo de Trabajo

### Escenario 1: Nuevo Cliente que Compra

```
1. Cajero busca cliente: "Juan Pérez"
   GET /customers/search?query=Juan

2. No existe → Crear en catálogo maestro
   POST /customers/
   {
     "name": "Juan Pérez",
     "phone": "+1234567890"
   }
   → customer_id = 1

3. Asociar a empresa
   POST /companies/1/customers
   {
     "customer_id": 1,
     "is_vip": false
   }
   → company_customer_id = 1

4. Registrar venta (próximo módulo)
   POST /companies/1/sales
   {
     "customer_id": 1,
     ...
   }

5. Estadísticas se actualizan automáticamente ✨
   - first_purchase_date = hoy
   - total_purchases = 1
   - total_spent = $50.00
```

### Escenario 2: Cliente Existente Compra en Nueva Empresa

```
1. Buscar cliente existente
   GET /customers/search?query=1234567890
   → customer_id = 1 (ya existe)

2. Verificar si está asociado a esta empresa
   GET /companies/2/customers
   → No está en la lista

3. Asociar a la nueva empresa
   POST /companies/2/customers
   {
     "customer_id": 1,
     "discount_percentage": 5.0
   }

4. Cliente ahora está en 2 empresas con info diferente ✓
```

### Escenario 3: Cliente Regular que Regresa

```
1. Buscar por teléfono
   GET /customers/search?query=+1234567890
   → Encuentra customer_id = 1

2. Ya está asociado a la empresa
   → Usar directamente en la venta

3. Al completar venta, estadísticas se actualizan:
   - last_purchase_date = hoy
   - total_purchases += 1
   - total_spent += $30.00
```

---

## 📋 Endpoints Implementados (14 total)

### Catálogo Maestro (6 endpoints)

| Método | Endpoint                   | Autenticación | Descripción                      |
| ------ | -------------------------- | ------------- | -------------------------------- |
| POST   | `/customers/`              | 🔒 Usuario    | Crear cliente en catálogo        |
| GET    | `/customers/`              | ❌ Público    | Listar todos los clientes        |
| GET    | `/customers/search`        | 🔒 Usuario    | Buscar por nombre/teléfono/email |
| GET    | `/customers/{customer_id}` | ❌ Público    | Obtener cliente con empresas     |
| PUT    | `/customers/{customer_id}` | 🔒 Usuario    | Actualizar cliente base          |
| DELETE | `/customers/{customer_id}` | 🔐 Admin      | Eliminar cliente                 |

### Clientes por Empresa (8 endpoints)

| Método | Endpoint                            | Autenticación | Descripción                |
| ------ | ----------------------------------- | ------------- | -------------------------- |
| POST   | `/companies/{id}/customers`         | 🔒 Usuario    | Asociar cliente a empresa  |
| GET    | `/companies/{id}/customers`         | 🔒 Usuario    | Listar clientes de empresa |
| GET    | `/companies/{id}/customers/{id}`    | 🔒 Usuario    | Obtener cliente específico |
| PUT    | `/companies/{id}/customers/{id}`    | 🔒 Usuario    | Actualizar info específica |
| DELETE | `/companies/{id}/customers/{id}`    | 🔒 Usuario    | Desasociar cliente         |
| GET    | `/companies/{id}/customers/vip`     | 🔒 Usuario    | Solo clientes VIP          |
| GET    | `/companies/{id}/customers/top`     | 🔒 Usuario    | Top clientes por gasto     |
| GET    | `/companies/{id}/customers/blocked` | 🔒 Usuario    | Clientes bloqueados        |

---

## ✨ Funcionalidades Destacadas

### 🔍 Búsqueda Inteligente

Busca en múltiples campos simultáneamente:

- Nombre del cliente
- Email
- Teléfono

```bash
GET /customers/search?query=Juan
GET /customers/search?query=+1234567890
GET /customers/search?query=juan@email.com
```

### ⭐ Sistema VIP

- Marcar clientes como VIP por empresa
- Descuentos personalizados
- Listado rápido de clientes VIP

### 📊 Estadísticas Automáticas

Se actualizan automáticamente con cada venta:

- Primera compra
- Última compra
- Total de compras
- Total gastado

### 🚫 Sistema de Bloqueo

- Bloquear clientes problemáticos
- Registrar razón del bloqueo
- Listar clientes bloqueados

### 💰 Límite de Crédito

- Configurar límite por cliente-empresa
- Útil para ventas a crédito (futuro)

---

## 🎯 Casos de Uso

### Restaurante

```json
{
  "name": "Roberto Gómez",
  "phone": "+52123456789",
  "notes": "Prefiere mesa cerca de la ventana"
}

// Info específica del restaurante
{
  "customer_id": 1,
  "is_vip": true,
  "discount_percentage": 15.0,
  "notes": "Cliente frecuente - cumpleaños: 15 de Marzo"
}
```

### Tienda de Ropa

```json
{
  "name": "Ana Martínez",
  "email": "ana@email.com",
  "phone": "+52987654321"
}

// Info específica de la tienda
{
  "customer_id": 2,
  "internal_code": "VIP-2024-001",
  "is_vip": true,
  "discount_percentage": 20.0,
  "notes": "Talla: M, Color favorito: Azul"
}
```

### Ferretería

```json
{
  "name": "Construcciones XYZ S.A.",
  "document_id": "RFC123456789",
  "phone": "+52555555555",
  "address": "Av. Industrial 100"
}

// Info específica de la ferretería
{
  "customer_id": 3,
  "credit_limit": 50000.0,
  "discount_percentage": 10.0,
  "notes": "Compras mayoreo - facturación mensual"
}
```

---

## 🔧 Ejemplos de Uso

### Crear Cliente y Asociar a Empresa

```bash
# 1. Crear cliente en catálogo maestro
curl -X POST "http://localhost:8000/customers/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Carlos Rodríguez",
    "email": "carlos@email.com",
    "phone": "+1234567890",
    "document_id": "12345678"
  }'

# Respuesta: { "id": 1, ... }

# 2. Asociar a empresa
curl -X POST "http://localhost:8000/companies/1/customers" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "is_vip": true,
    "discount_percentage": 10.0,
    "notes": "Cliente preferencial"
  }'
```

### Buscar Cliente

```bash
# Por nombre
curl "http://localhost:8000/customers/search?query=Carlos" \
  -H "Authorization: Bearer $TOKEN"

# Por teléfono
curl "http://localhost:8000/customers/search?query=+1234567890" \
  -H "Authorization: Bearer $TOKEN"

# Por email
curl "http://localhost:8000/customers/search?query=carlos@email.com" \
  -H "Authorization: Bearer $TOKEN"
```

### Listar Clientes de Empresa

```bash
# Todos los clientes
curl "http://localhost:8000/companies/1/customers" \
  -H "Authorization: Bearer $TOKEN"

# Solo clientes VIP
curl "http://localhost:8000/companies/1/customers/vip" \
  -H "Authorization: Bearer $TOKEN"

# Top 10 clientes
curl "http://localhost:8000/companies/1/customers/top?limit=10" \
  -H "Authorization: Bearer $TOKEN"

# Con búsqueda
curl "http://localhost:8000/companies/1/customers?search=Carlos" \
  -H "Authorization: Bearer $TOKEN"
```

### Actualizar Cliente

```bash
# Actualizar info base (afecta todas las empresas)
curl -X PUT "http://localhost:8000/customers/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"phone": "+0000000000"}'

# Actualizar info específica de empresa
curl -X PUT "http://localhost:8000/companies/1/customers/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "is_vip": true,
    "discount_percentage": 20.0
  }'
```

### Bloquear Cliente

```bash
curl -X PUT "http://localhost:8000/companies/1/customers/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "blocked": true,
    "blocked_reason": "Cheques sin fondos",
    "is_active": false
  }'
```

---

## 🔐 Validaciones Implementadas

✅ **Email único** - No puede haber dos clientes con el mismo email  
✅ **Documento único** - No puede haber dos clientes con el mismo documento  
✅ **Relación única** - Un cliente solo puede asociarse una vez por empresa  
✅ **Verificación de existencia** - Cliente y empresa deben existir antes de asociar  
✅ **Permisos** - Solo Admin/Owner pueden eliminar del catálogo

---

## 📊 Estadísticas y Métricas

### Datos Automáticos por Cliente-Empresa:

- **Primera compra:** Se registra automáticamente en la primera venta
- **Última compra:** Se actualiza con cada venta
- **Total compras:** Contador automático
- **Total gastado:** Suma acumulativa

### Función de Actualización (para usar desde ventas):

```python
# Se llamará automáticamente al crear una venta
crud_customers.update_customer_stats(
    db=db,
    company_customer_id=1,
    sale_total=150.00,
    sale_date=datetime.now()
)
```

---

## 🎨 Filtros y Búsquedas

### Filtros Disponibles:

- **search** - Busca en nombre, email o teléfono
- **only_active** - Solo clientes activos (default: true)
- **only_vip** - Solo clientes VIP (default: false)
- **skip/limit** - Paginación

### Endpoints Especiales:

- `/customers/vip` - Clientes VIP de la empresa
- `/customers/top` - Mejores clientes por gasto
- `/customers/blocked` - Clientes bloqueados

---

## 💡 Ventajas del Sistema

### ✅ Catálogo Compartido

- Cliente registrado una vez sirve para todas las empresas
- Evita duplicación de datos
- Búsquedas más rápidas

### ✅ Info Específica por Empresa

- Cada empresa tiene sus propias notas
- Descuentos personalizados por empresa
- Cliente puede ser VIP en una empresa y normal en otra
- Estadísticas independientes

### ✅ Privacidad

- Las notas de una empresa no las ve otra
- Cada empresa gestiona sus propios clientes
- Control granular de acceso

---

## 📈 Próximas Integraciones

Cuando se implemente el **Sistema de Ventas**, las estadísticas se actualizarán automáticamente:

```python
# Al crear venta:
sale = create_sale(...)

# Actualizar estadísticas del cliente
company_customer = get_company_customer_by_customer_and_company(
    customer_id=sale.customer_id,
    company_id=sale.company_id
)

if company_customer:
    update_customer_stats(
        company_customer_id=company_customer.id,
        sale_total=sale.total,
        sale_date=sale.created_at
    )
```

---

## 🧪 Testing

### Ejecutar Script de Prueba:

```bash
python test_customers.py
```

### Prueba Manual en Swagger:

```
http://localhost:8000/docs
→ Sección "Clientes"
→ Sección "Clientes por Empresa"
```

---

## 📊 Estadísticas del Módulo

**Total de Archivos:**

- 1 modelo nuevo (Customer, CompanyCustomer)
- 10 schemas nuevos
- 1 archivo CRUD (crud_customers.py - 280 líneas)
- 14 endpoints nuevos
- 1 script de prueba

**Total de Endpoints en el Sistema:** 59 endpoints

**Distribución:**

- Catálogo maestro: 6 endpoints
- Por empresa: 8 endpoints

---

## 🚀 Estado del Proyecto

**Módulos Completados:**

- ✅ Autenticación JWT
- ✅ Usuarios y Empresas
- ✅ Planes de Suscripción
- ✅ **Productos** (catálogo + empresa)
- ✅ **Clientes** (catálogo + empresa) ✨ NUEVO

**Próximo Módulo Crítico:**

- ❌ **Sistema de Ventas/Transacciones** (Core del sistema)

---

**Implementado:** 12 de Octubre, 2025  
**Versión:** 1.1.0  
**Progreso:** 43% completo
