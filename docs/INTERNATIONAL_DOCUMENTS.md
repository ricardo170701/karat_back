# 🌎 Sistema de Identificación Internacional - Karat API

## 📋 Resumen

Sistema de identificación de clientes con soporte para **múltiples países** usando 3 campos separados:

- `country_code` - Código ISO del país (2 letras)
- `document_type` - Tipo de documento
- `document_number` - Número del documento

---

## 🏗️ Estructura de Campos

### Campos en Modelo `Customer`:

```python
# Sistema de identificación internacional
country_code = String(2)      # Código ISO 3166-1 alpha-2
document_type = String(10)    # Tipo de documento del país
document_number = String(50)  # Solo el número

# Restricción única
UNIQUE (country_code, document_type, document_number)
```

---

## 🌍 Tipos de Documentos por País

### 🇻🇪 Venezuela (VE)

| Tipo | Descripción         |
| ---- | ------------------- |
| V    | Venezolano          |
| E    | Extranjero          |
| J    | Jurídico (Empresas) |
| G    | Gobierno            |

**Ejemplo:**

```json
{
  "name": "Ricardo Mardelli",
  "country_code": "VE",
  "document_type": "V",
  "document_number": "12345678",
  "phone": "+58412123456"
}
```

**Formato completo:** `VE-V-12345678`

---

### 🇨🇴 Colombia (CO)

| Tipo | Descripción                         |
| ---- | ----------------------------------- |
| CC   | Cédula de Ciudadanía                |
| CE   | Cédula de Extranjería               |
| TI   | Tarjeta de Identidad                |
| NIT  | Número de Identificación Tributaria |
| PP   | Pasaporte                           |

**Ejemplo:**

```json
{
  "name": "Carlos Gómez",
  "country_code": "CO",
  "document_type": "CC",
  "document_number": "1234567890"
}
```

---

### 🇦🇷 Argentina (AR)

| Tipo | Descripción                              |
| ---- | ---------------------------------------- |
| DNI  | Documento Nacional de Identidad          |
| CUIL | Código Único de Identificación Laboral   |
| CUIT | Clave Única de Identificación Tributaria |
| LE   | Libreta de Enrolamiento                  |
| LC   | Libreta Cívica                           |

**Ejemplo:**

```json
{
  "name": "Ana Martínez",
  "country_code": "AR",
  "document_type": "DNI",
  "document_number": "35123456"
}
```

---

### 🇲🇽 México (MX)

| Tipo | Descripción                          |
| ---- | ------------------------------------ |
| RFC  | Registro Federal de Contribuyentes   |
| CURP | Clave Única de Registro de Población |
| INE  | Credencial para Votar                |
| PP   | Pasaporte                            |

**Ejemplo:**

```json
{
  "name": "José Hernández",
  "country_code": "MX",
  "document_type": "RFC",
  "document_number": "HEOJ850101ABC"
}
```

---

### 🇨🇱 Chile (CL)

| Tipo | Descripción          |
| ---- | -------------------- |
| RUT  | Rol Único Tributario |
| RUN  | Rol Único Nacional   |

**Ejemplo:**

```json
{
  "name": "Pedro Silva",
  "country_code": "CL",
  "document_type": "RUT",
  "document_number": "12345678-9"
}
```

---

### 🇵🇪 Perú (PE)

| Tipo | Descripción                      |
| ---- | -------------------------------- |
| DNI  | Documento Nacional de Identidad  |
| CE   | Carné de Extranjería             |
| RUC  | Registro Único de Contribuyentes |
| PP   | Pasaporte                        |

---

### 🇺🇸 Estados Unidos (US)

| Tipo | Descripción            |
| ---- | ---------------------- |
| SSN  | Social Security Number |
| DL   | Driver License         |
| PP   | Passport               |

---

### 🌐 Otros Países

| País        | Código | Tipo Común |
| ----------- | ------ | ---------- |
| 🇪🇸 España   | ES     | DNI, NIE   |
| 🇧🇷 Brasil   | BR     | CPF, CNPJ  |
| 🇵🇦 Panamá   | PA     | CIP        |
| 🇪🇨 Ecuador  | EC     | CI         |
| 🇧🇴 Bolivia  | BO     | CI         |
| 🇵🇾 Paraguay | PY     | CI         |
| 🇺🇾 Uruguay  | UY     | CI         |

---

## 📝 Ejemplos de Creación

### Cliente Venezolano Completo:

```bash
curl -X POST "http://localhost:8000/customers/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ricardo Mardelli",
    "country_code": "VE",
    "document_type": "V",
    "document_number": "12345678",
    "email": "ricardo@gmail.com",
    "phone": "+58412123456",
    "address": "Caracas, Venezuela"
  }'
```

### Cliente sin Documento (Compra Ocasional):

```bash
curl -X POST "http://localhost:8000/customers/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Cliente Ocasional",
    "phone": "+1234567890"
  }'
```

### Empresa Venezolana:

```bash
curl -X POST "http://localhost:8000/customers/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Inversiones ABC C.A.",
    "country_code": "VE",
    "document_type": "J",
    "document_number": "123456789",
    "email": "contacto@abc.com"
  }'
```

---

## 🔍 Búsquedas

### Por Documento Completo:

```bash
# Buscar VE-V-12345678
GET /customers/search?query=V-12345678
```

### Por Solo el Número:

```bash
# Buscar solo por número
GET /customers/search?query=12345678
```

### Por País:

```python
# En futuras versiones podríamos agregar:
GET /customers/?country=VE
```

---

## ✅ Validaciones Implementadas

### ✓ Unicidad por Documento Internacional:

```
NO pueden existir:
  - VE-V-12345678 (Cliente 1)
  - VE-V-12345678 (Cliente 2)  ❌ ERROR

SÍ pueden existir:
  - VE-V-12345678 (Venezuela)
  - CO-V-12345678 (Colombia)  ✓ OK (diferente país)
```

### ✓ Validación de Email:

```
- Email único global (aunque sean de diferentes países)
```

### ✓ Campos Opcionales:

```
- Puedes crear cliente SIN documento
- Útil para:
  - Ventas rápidas sin registro completo
  - Clientes ocasionales
  - Sistema de mesa (restaurantes)
```

---

## 🎯 Casos de Uso

### Restaurante en Venezuela:

```json
{
  "name": "María González",
  "country_code": "VE",
  "document_type": "V",
  "document_number": "18765432",
  "phone": "+58424987654",
  "notes": "Mesa preferida: 5"
}
```

### Tienda con Clientes de Múltiples Países:

```json
// Cliente Venezolano
{
  "name": "Juan Pérez",
  "country_code": "VE",
  "document_type": "V",
  "document_number": "12345678"
}

// Cliente Colombiano
{
  "name": "Pedro Ramírez",
  "country_code": "CO",
  "document_type": "CC",
  "document_number": "987654321"
}
```

### Ferretería con Empresas:

```json
{
  "name": "Construcciones del Sur C.A.",
  "country_code": "VE",
  "document_type": "J",
  "document_number": "405123456",
  "email": "ventas@construccionesdelsur.com",
  "phone": "+582129876543"
}
```

---

## 📊 Respuesta del Sistema

### Al crear cliente venezolano:

```json
{
  "id": 1,
  "name": "Ricardo Mardelli",
  "email": "ricardo@gmail.com",
  "phone": "+58412123456",
  "country_code": "VE",
  "document_type": "V",
  "document_number": "12345678",
  "address": "Caracas, Venezuela",
  "notes": null,
  "is_active": true,
  "created_by": 1,
  "created_at": "2025-10-12T15:30:00Z",
  "updated_at": null
}
```

---

## 🔧 Búsqueda Mejorada

El sistema buscará en:

- Nombre
- Email
- Teléfono
- **Número de documento** (nuevo)

```bash
# Todas estas búsquedas encontrarán al cliente:
GET /customers/search?query=Ricardo
GET /customers/search?query=ricardo@gmail.com
GET /customers/search?query=+58412123456
GET /customers/search?query=12345678
```

---

## 🚀 Compatibilidad

### ✅ Retrocompatible:

- Campo `document_id` legacy aún funciona
- Clientes antiguos no se rompen
- Puedes migrar gradualmente

### ✅ Flexible:

- Clientes con documento completo
- Clientes con solo teléfono
- Clientes con solo email
- Clientes sin ninguna identificación

---

## 💡 Helper Functions (Futuras)

```python
# Obtener documento formateado
def get_formatted_document(customer):
    if all([customer.country_code, customer.document_type, customer.document_number]):
        return f"{customer.country_code}-{customer.document_type}-{customer.document_number}"
    return customer.document_id or "Sin documento"

# Ejemplos:
# VE-V-12345678
# CO-CC-1234567890
# AR-DNI-35123456
```

---

## 📈 Próximas Mejoras Sugeridas

1. **Validación de formatos** por país

   - Venezuela: V debe tener 7-8 dígitos
   - Colombia: CC debe tener 10 dígitos
   - Etc.

2. **Catálogo de países** (tabla `countries`)

   - Lista de códigos ISO válidos
   - Tipos de documento por país

3. **Autocompletar** tipos de documento según país seleccionado

4. **Validación de dígitos verificadores** (Chile RUT, etc.)

---

**Implementado:** 12 de Octubre, 2025  
**Sistema:** Internacional y escalable  
**Estado:** ✅ Completado y funcionando
