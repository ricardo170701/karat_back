# 📋 Documentación del Sistema de Ventas (Carrito de Compras)

## 🎯 Descripción General

El sistema de ventas funciona como un **carrito de compras** que permite:

- Crear una venta vacía (carrito)
- Agregar productos al carrito
- Modificar cantidades y precios mientras esté PENDIENTE
- Completar la venta (cierra el carrito y actualiza el stock)
- Cancelar o reembolsar ventas

---

## 🔄 Estados de Venta

| Estado        | Descripción       | ¿Se puede modificar? |
| ------------- | ----------------- | -------------------- |
| `PENDIENTE`   | Carrito abierto   | ✅ Sí                |
| `COMPLETADA`  | Venta cerrada     | ❌ No                |
| `CANCELADA`   | Venta cancelada   | ❌ No                |
| `REEMBOLSADA` | Venta reembolsada | ❌ No                |

---

## 📝 Flujo de Uso

### 1️⃣ Crear una Venta (Carrito Vacío)

```http
POST /companies/{company_id}/sales
```

**Body:**

```json
{
  "customer_id": 1, // Opcional
  "sale_number": "VENTA-001", // Opcional
  "payment_method": "efectivo", // efectivo, tarjeta_debito, tarjeta_credito, transferencia, otro
  "notes": "Venta de prueba" // Opcional
}
```

**Respuesta:**

```json
{
  "id": 1,
  "company_id": 1,
  "cashier_id": 1,
  "customer_id": 1,
  "status": "pendiente",
  "subtotal": 0.0,
  "tax": 0.0,
  "discount": 0.0,
  "total": 0.0,
  "payment_method": "efectivo",
  "sale_date": "2025-10-13T10:30:00",
  ...
}
```

---

### 2️⃣ Agregar Productos al Carrito

```http
POST /companies/{company_id}/sales/{sale_id}/items
```

**Body:**

```json
{
  "company_product_id": 5,
  "quantity": 2,
  "discount": 0.0, // Descuento opcional por item
  "notes": "Cliente pidió empaque especial" // Opcional
}
```

**Características:**

- ✅ Valida stock disponible automáticamente
- ✅ Toma el precio del producto al momento de la venta
- ✅ Calcula subtotal automáticamente
- ✅ Recalcula totales de la venta

---

### 3️⃣ Modificar Items del Carrito

```http
PUT /companies/{company_id}/sales/{sale_id}/items/{item_id}
```

**Body:**

```json
{
  "quantity": 3, // Nueva cantidad
  "discount": 5.0 // Nuevo descuento
}
```

---

### 4️⃣ Eliminar Items del Carrito

```http
DELETE /companies/{company_id}/sales/{sale_id}/items/{item_id}
```

---

### 5️⃣ Completar la Venta (Cerrar el Carrito)

```http
POST /companies/{company_id}/sales/{sale_id}/complete
```

**Body:**

```json
{
  "payment_method": "tarjeta_credito", // Opcional
  "tax": 10.0, // IVA u otros impuestos (opcional)
  "discount": 5.0, // Descuento general (opcional)
  "notes": "Cliente pagó con Visa" // Opcional
}
```

**¿Qué hace al completar?**

1. ✅ Cambia estado a `COMPLETADA`
2. ✅ **Actualiza el stock** (resta las cantidades vendidas)
3. ✅ **Actualiza estadísticas del cliente** (total_purchases, total_spent)
4. ✅ Registra la fecha de completado
5. ❌ Ya no se puede modificar

---

## 🛡️ Operaciones Especiales

### Cancelar una Venta

```http
POST /companies/{company_id}/sales/{sale_id}/cancel
```

**Query Params:**

- `reason`: Motivo de cancelación (opcional)

**¿Qué hace?**

- Si está PENDIENTE: simplemente cancela
- Si está COMPLETADA: **restaura el stock**

---

### Reembolsar una Venta

```http
POST /companies/{company_id}/sales/{sale_id}/refund
```

**Query Params:**

- `reason`: Motivo del reembolso (opcional)

**¿Qué hace?**

1. ✅ **Restaura el stock**
2. ✅ **Revierte estadísticas del cliente**
3. ✅ Cambia estado a `REEMBOLSADA`

---

## 📊 Consultas y Estadísticas

### Listar Ventas

```http
GET /companies/{company_id}/sales
```

**Query Params:**

- `skip`: Paginación (default: 0)
- `limit`: Límite (default: 100)
- `status`: Filtrar por estado (pendiente, completada, etc.)

---

### Listar Carritos Abiertos

```http
GET /companies/{company_id}/sales/pending
```

Devuelve todas las ventas con estado PENDIENTE.

---

### Obtener Venta con Detalles

```http
GET /companies/{company_id}/sales/{sale_id}
```

Devuelve la venta con:

- Todos sus items
- Detalles de productos
- Información del cliente
- Información del cajero

---

### Estadísticas Diarias

```http
GET /companies/{company_id}/sales/stats/daily
```

**Respuesta:**

```json
{
  "total_sales": 1500.0,
  "transactions_count": 25,
  "average_ticket": 60.0
}
```

---

## 🔍 Métodos de Pago Disponibles

- `efectivo`
- `tarjeta_debito`
- `tarjeta_credito`
- `transferencia`
- `otro`

---

## ⚠️ Validaciones Importantes

### ✅ Al agregar productos:

- Valida que el producto pertenece a la empresa
- Valida que hay stock suficiente
- Valida que la venta está PENDIENTE

### ✅ Al completar venta:

- Debe tener al menos 1 item
- Debe estar en estado PENDIENTE
- Actualiza stock automáticamente

### ✅ Al cancelar/reembolsar:

- Restaura el stock automáticamente
- Revierte estadísticas del cliente

---

## 🚀 Ejemplo de Flujo Completo

```javascript
// 1. Crear carrito vacío
POST /companies/1/sales
{
  "customer_id": 5,
  "payment_method": "efectivo"
}
// Respuesta: { "id": 10, "status": "pendiente", ... }

// 2. Agregar productos
POST /companies/1/sales/10/items
{
  "company_product_id": 3,
  "quantity": 5
}

POST /companies/1/sales/10/items
{
  "company_product_id": 7,
  "quantity": 2
}

// 3. Ver carrito
GET /companies/1/sales/10
// Verifica totales y productos

// 4. Completar venta
POST /companies/1/sales/10/complete
{
  "tax": 15.0,
  "notes": "Cliente pagó en efectivo"
}
// ✅ Stock actualizado automáticamente
// ✅ Estadísticas del cliente actualizadas
// ✅ Venta cerrada (no se puede modificar)
```

---

## 📌 Notas Técnicas

1. **Stock:** Se actualiza solo al completar la venta, no al agregar al carrito
2. **Precios:** Se toma un snapshot del precio al agregar al carrito
3. **Totales:** Se recalculan automáticamente al modificar items
4. **Permisos:** El usuario debe pertenecer a la empresa para crear ventas
5. **Cashier:** El usuario autenticado se registra como cajero automáticamente

---

## 🎨 Casos de Uso

### Caso 1: Venta Rápida (sin cliente registrado)

```json
POST /companies/1/sales
{
  "payment_method": "efectivo"
  // customer_id es opcional
}
```

### Caso 2: Venta a Cliente VIP con Descuento

```json
// Crear venta
POST /companies/1/sales
{ "customer_id": 8 }

// Agregar productos con descuento
POST /companies/1/sales/{id}/items
{
  "company_product_id": 5,
  "quantity": 10,
  "discount": 50.0  // $50 de descuento
}

// Completar con descuento adicional
POST /companies/1/sales/{id}/complete
{
  "discount": 100.0,  // $100 descuento general
  "notes": "Cliente VIP - 15% descuento"
}
```

### Caso 3: Corrección de Venta (reembolso)

```json
// Si se cometió un error en una venta completada
POST /companies/1/sales/15/refund
?reason=Error en producto - cliente devolvió mercancía
```

---

## 🔗 Endpoints Relacionados

- Ver productos disponibles: `GET /companies/{id}/products`
- Ver clientes: `GET /companies/{id}/customers`
- Agregar cliente: `POST /customers/` → `POST /companies/{id}/customers`

---

**¡El sistema está listo para reemplazar el cuaderno! 📝✨**
