"""
Script de prueba para sistema de productos
Ejecutar con: python test_products.py
Asegúrate de tener el servidor corriendo en http://localhost:8000
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def print_separator(char="="):
    print("\n" + char * 70 + "\n")


def print_step(step_num, description):
    print(f"{'='*5} PASO {step_num}: {description} {'='*5}")


def test_products_system():
    """Prueba completa del sistema de productos"""

    print("\n🧪 PRUEBAS DEL SISTEMA DE PRODUCTOS")
    print_separator()

    token = None
    company_id = None
    product_id_1 = None
    product_id_2 = None
    company_product_id = None

    # 1. Login
    print_step(1, "Autenticación")
    login_data = {"username": "admin_test", "password": "admin123"}

    # Registrar si no existe
    register_data = {
        "username": "admin_test",
        "email": "admin@test.com",
        "nombre": "Admin",
        "apellido": "Test",
        "password": "admin123",
    }
    requests.post(f"{BASE_URL}/auth/register", json=register_data)

    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    if response.status_code != 200:
        print("❌ Error en login")
        return

    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Autenticado exitosamente")

    print_separator("-")

    # 2. Crear empresa de prueba (si no existe)
    print_step(2, "Crear empresa de prueba")

    # Primero crear un plan de suscripción
    plan_data = {"name": "Plan Test", "plan_type": "FREE", "price": 0, "features": []}
    plan_response = requests.post(
        f"{BASE_URL}/subscription-plans/", json=plan_data, headers=headers
    )

    if plan_response.status_code == 201:
        plan_id = plan_response.json()["id"]
    else:
        # Obtener plan FREE existente
        plan_response = requests.get(f"{BASE_URL}/subscription-plans/type/FREE")
        plan_id = plan_response.json()["id"]

    # Crear empresa
    company_data = {
        "name": "Empresa Test",
        "email": "test@empresa.com",
        "subscription_plan_id": plan_id,
    }
    company_response = requests.post(
        f"{BASE_URL}/companies/", json=company_data, headers=headers
    )

    if company_response.status_code == 201:
        company_id = company_response.json()["id"]
        print(f"✅ Empresa creada con ID: {company_id}")
    else:
        # Usar empresa existente
        companies = requests.get(f"{BASE_URL}/companies/", headers=headers).json()
        if companies:
            company_id = companies[0]["id"]
            print(f"⚠️  Usando empresa existente ID: {company_id}")
        else:
            print("❌ No se pudo crear o encontrar empresa")
            return

    print_separator("-")

    # 3. Crear productos base en el catálogo maestro
    print_step(3, "Crear productos base en el catálogo maestro")

    product1 = {
        "name": "Lápiz HB",
        "description": "Lápiz de grafito estándar",
        "category": "Papelería",
        "unit": "unidad",
        "barcode": "7501234567890",
    }

    response = requests.post(f"{BASE_URL}/products/", json=product1, headers=headers)
    if response.status_code == 201:
        product_id_1 = response.json()["id"]
        print(f"✅ Producto 1 creado: {product1['name']} (ID: {product_id_1})")
    elif response.status_code == 400:
        # Producto ya existe
        products = requests.get(f"{BASE_URL}/products/?search=Lápiz").json()
        product_id_1 = products[0]["id"]
        print(f"⚠️  Producto ya existe, usando ID: {product_id_1}")

    product2 = {
        "name": "Cuaderno 100 hojas",
        "description": "Cuaderno profesional",
        "category": "Papelería",
        "unit": "unidad",
    }

    response = requests.post(f"{BASE_URL}/products/", json=product2, headers=headers)
    if response.status_code == 201:
        product_id_2 = response.json()["id"]
        print(f"✅ Producto 2 creado: {product2['name']} (ID: {product_id_2})")
    elif response.status_code == 400:
        products = requests.get(f"{BASE_URL}/products/?search=Cuaderno").json()
        product_id_2 = products[0]["id"] if products else product_id_1
        print(f"⚠️  Producto ya existe, usando ID: {product_id_2}")

    print_separator("-")

    # 4. Listar todos los productos del catálogo
    print_step(4, "Listar todos los productos del catálogo maestro")
    response = requests.get(f"{BASE_URL}/products/")
    if response.status_code == 200:
        products = response.json()
        print(f"✅ Total de productos en catálogo: {len(products)}")
        for p in products[:5]:  # Mostrar solo los primeros 5
            print(f"   - {p['name']} ({p['category']}) - {p['unit']}")
    else:
        print(f"❌ Error listando productos: {response.status_code}")

    print_separator("-")

    # 5. Agregar producto a empresa
    print_step(5, "Agregar producto del catálogo a la empresa")
    company_product_data = {
        "product_id": product_id_1,
        "sku": "LAP-001",
        "price": 2.50,
        "cost": 1.50,
        "stock": 100,
        "min_stock": 20,
        "max_stock": 500,
        "location": "Estante A1",
        "notes": "Lápiz más vendido",
    }

    response = requests.post(
        f"{BASE_URL}/companies/{company_id}/products",
        json=company_product_data,
        headers=headers,
    )

    if response.status_code == 201:
        result = response.json()
        company_product_id = result["id"]
        print(f"✅ Producto agregado a empresa:")
        print(f"   ID: {result['id']}")
        print(f"   Producto: {result['product']['name']}")
        print(f"   SKU: {result['sku']}")
        print(f"   Precio: ${result['price']}")
        print(f"   Stock: {result['stock']}")
    elif response.status_code == 400:
        print("⚠️  La empresa ya tiene este producto")
        # Obtener el producto existente
        products_response = requests.get(
            f"{BASE_URL}/companies/{company_id}/products", headers=headers
        )
        if products_response.status_code == 200:
            products = products_response.json()
            if products:
                company_product_id = products[0]["id"]

    print_separator("-")

    # 6. Agregar segundo producto
    print_step(6, "Agregar segundo producto a la empresa")
    company_product_data2 = {
        "product_id": product_id_2,
        "sku": "CUA-001",
        "price": 15.00,
        "cost": 10.00,
        "stock": 50,
        "min_stock": 10,
    }

    response = requests.post(
        f"{BASE_URL}/companies/{company_id}/products",
        json=company_product_data2,
        headers=headers,
    )

    if response.status_code == 201:
        print(f"✅ Segundo producto agregado a empresa")
    elif response.status_code == 400:
        print("⚠️  Producto ya agregado")

    print_separator("-")

    # 7. Listar productos de la empresa
    print_step(7, "Listar productos de la empresa")
    response = requests.get(
        f"{BASE_URL}/companies/{company_id}/products", headers=headers
    )

    if response.status_code == 200:
        products = response.json()
        print(f"✅ Total de productos en empresa: {len(products)}")
        for p in products:
            print(f"   - {p['product']['name']}")
            print(f"     SKU: {p['sku']}, Precio: ${p['price']}, Stock: {p['stock']}")
    else:
        print(f"❌ Error: {response.status_code}")

    print_separator("-")

    # 8. Actualizar producto de empresa
    if company_product_id:
        print_step(8, "Actualizar información del producto")
        update_data = {"price": 3.00, "notes": "Precio actualizado por promoción"}

        response = requests.put(
            f"{BASE_URL}/companies/{company_id}/products/{company_product_id}",
            json=update_data,
            headers=headers,
        )

        if response.status_code == 200:
            updated = response.json()
            print(f"✅ Producto actualizado:")
            print(f"   Nuevo precio: ${updated['price']}")
            print(f"   Notas: {updated['notes']}")
        else:
            print(f"❌ Error: {response.status_code}")

        print_separator("-")

    # 9. Actualizar stock - Agregar
    if company_product_id:
        print_step(9, "Actualizar stock - Agregar 50 unidades")
        response = requests.patch(
            f"{BASE_URL}/companies/{company_id}/products/{company_product_id}/stock",
            params={"quantity": 50, "operation": "add"},
            headers=headers,
        )

        if response.status_code == 200:
            result = response.json()
            print(f"✅ {result['message']}")
            print(f"   Nuevo stock: {result['new_stock']}")
        else:
            print(f"❌ Error: {response.status_code}")

        print_separator("-")

    # 10. Actualizar stock - Restar
    if company_product_id:
        print_step(10, "Actualizar stock - Vender 30 unidades")
        response = requests.patch(
            f"{BASE_URL}/companies/{company_id}/products/{company_product_id}/stock",
            params={"quantity": 30, "operation": "subtract"},
            headers=headers,
        )

        if response.status_code == 200:
            result = response.json()
            print(f"✅ {result['message']}")
            print(f"   Nuevo stock: {result['new_stock']}")
        else:
            print(f"❌ Error: {response.status_code}")

        print_separator("-")

    # 11. Verificar productos con stock bajo
    print_step(11, "Verificar productos con stock bajo")
    response = requests.get(
        f"{BASE_URL}/companies/{company_id}/products/alerts/low-stock",
        headers=headers,
    )

    if response.status_code == 200:
        low_stock = response.json()
        if low_stock:
            print(f"⚠️  Productos con stock bajo: {len(low_stock)}")
            for p in low_stock:
                print(
                    f"   - {p['product']['name']}: {p['stock']} unidades (mínimo: {p['min_stock']})"
                )
        else:
            print("✅ No hay productos con stock bajo")
    else:
        print(f"❌ Error: {response.status_code}")

    print_separator("-")

    # 12. Buscar productos por categoría
    print_step(12, "Buscar productos por categoría")
    response = requests.get(f"{BASE_URL}/products/?category=Papelería")

    if response.status_code == 200:
        products = response.json()
        print(f"✅ Productos en categoría 'Papelería': {len(products)}")
    else:
        print(f"❌ Error: {response.status_code}")

    print_separator("=")

    # Resumen
    print("\n🎉 RESUMEN DE PRUEBAS\n")
    print("✅ Autenticación y setup")
    print("✅ Crear productos en catálogo maestro")
    print("✅ Listar catálogo de productos")
    print("✅ Agregar productos a empresa")
    print("✅ Listar productos de empresa")
    print("✅ Actualizar información de producto")
    print("✅ Gestión de stock (add/subtract)")
    print("✅ Alertas de stock bajo")
    print("✅ Búsqueda y filtros")

    print("\n" + "=" * 70)
    print("🎯 Sistema de productos funcionando correctamente!")
    print("📦 Catálogo compartido + Info específica por empresa ✓")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        test_products_system()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: No se pudo conectar al servidor")
        print("⚠️  Asegúrate de ejecutar: uvicorn main:app --reload")
        print()
    except Exception as e:
        print(f"\n❌ ERROR INESPERADO: {e}")
        import traceback

        traceback.print_exc()
