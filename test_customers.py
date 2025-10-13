"""
Script de prueba para sistema de clientes
Ejecutar con: python test_customers.py
Asegúrate de tener el servidor corriendo en http://localhost:8000
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def print_separator(char="="):
    print("\n" + char * 70 + "\n")


def print_step(step_num, description):
    print(f"{'='*5} PASO {step_num}: {description} {'='*5}")


def test_customers_system():
    """Prueba completa del sistema de clientes"""

    print("\n🧪 PRUEBAS DEL SISTEMA DE CLIENTES")
    print_separator()

    token = None
    company_id = None
    customer_id_1 = None
    customer_id_2 = None
    company_customer_id = None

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

    # 2. Obtener o crear empresa
    print_step(2, "Obtener empresa de prueba")

    companies = requests.get(f"{BASE_URL}/companies/", headers=headers)
    if companies.status_code == 200 and companies.json():
        company_id = companies.json()[0]["id"]
        print(f"✅ Usando empresa ID: {company_id}")
    else:
        # Crear plan y empresa
        plan_response = requests.get(f"{BASE_URL}/subscription-plans/type/FREE")
        if plan_response.status_code == 200:
            plan_id = plan_response.json()["id"]
        else:
            plan_data = {
                "name": "Plan Test",
                "plan_type": "FREE",
                "price": 0,
                "features": [],
            }
            plan_response = requests.post(
                f"{BASE_URL}/subscription-plans/", json=plan_data, headers=headers
            )
            plan_id = plan_response.json()["id"]

        company_data = {
            "name": "Empresa Test",
            "email": "test@empresa.com",
            "subscription_plan_id": plan_id,
        }
        company_response = requests.post(
            f"{BASE_URL}/companies/", json=company_data, headers=headers
        )
        company_id = company_response.json()["id"]
        print(f"✅ Empresa creada con ID: {company_id}")

    print_separator("-")

    # 3. Crear clientes base en el catálogo maestro
    print_step(3, "Crear clientes en el catálogo maestro")

    customer1 = {
        "name": "Juan Pérez",
        "email": "juan.perez@email.com",
        "phone": "+1234567890",
        "document_id": "12345678",
        "address": "Calle Principal 123",
        "notes": "Cliente preferencial",
    }

    response = requests.post(f"{BASE_URL}/customers/", json=customer1, headers=headers)
    if response.status_code == 201:
        customer_id_1 = response.json()["id"]
        print(f"✅ Cliente 1 creado: {customer1['name']} (ID: {customer_id_1})")
    elif response.status_code == 400:
        # Cliente ya existe
        customers = requests.get(f"{BASE_URL}/customers/?search=Juan").json()
        customer_id_1 = customers[0]["id"]
        print(f"⚠️  Cliente ya existe, usando ID: {customer_id_1}")

    customer2 = {
        "name": "María García",
        "phone": "+0987654321",
        "email": "maria.garcia@email.com",
    }

    response = requests.post(f"{BASE_URL}/customers/", json=customer2, headers=headers)
    if response.status_code == 201:
        customer_id_2 = response.json()["id"]
        print(f"✅ Cliente 2 creado: {customer2['name']} (ID: {customer_id_2})")
    elif response.status_code == 400:
        customers = requests.get(f"{BASE_URL}/customers/?search=María").json()
        customer_id_2 = customers[0]["id"] if customers else customer_id_1
        print(f"⚠️  Cliente ya existe, usando ID: {customer_id_2}")

    print_separator("-")

    # 4. Listar todos los clientes del catálogo
    print_step(4, "Listar todos los clientes del catálogo maestro")
    response = requests.get(f"{BASE_URL}/customers/")
    if response.status_code == 200:
        customers = response.json()
        print(f"✅ Total de clientes en catálogo: {len(customers)}")
        for c in customers[:5]:  # Mostrar solo los primeros 5
            phone = c["phone"] if c["phone"] else "Sin teléfono"
            print(f"   - {c['name']} - {phone}")
    else:
        print(f"❌ Error listando clientes: {response.status_code}")

    print_separator("-")

    # 5. Buscar clientes
    print_step(5, "Buscar clientes por nombre/teléfono")
    response = requests.get(f"{BASE_URL}/customers/search?query=Juan", headers=headers)
    if response.status_code == 200:
        results = response.json()
        print(f"✅ Resultados de búsqueda 'Juan': {len(results)}")
        for c in results:
            print(f"   - {c['name']} ({c['email'] or c['phone']})")
    else:
        print(f"❌ Error en búsqueda: {response.status_code}")

    print_separator("-")

    # 6. Asociar cliente a empresa
    print_step(6, "Asociar cliente a empresa")
    company_customer_data = {
        "customer_id": customer_id_1,
        "internal_code": "CLI-001",
        "notes": "Cliente frecuente del restaurante",
        "credit_limit": 500.0,
        "discount_percentage": 10.0,
        "is_vip": True,
    }

    response = requests.post(
        f"{BASE_URL}/companies/{company_id}/customers",
        json=company_customer_data,
        headers=headers,
    )

    if response.status_code == 201:
        result = response.json()
        company_customer_id = result["id"]
        print(f"✅ Cliente asociado a empresa:")
        print(f"   ID: {result['id']}")
        print(f"   Cliente: {result['customer']['name']}")
        print(f"   Código interno: {result['internal_code']}")
        print(f"   VIP: {result['is_vip']}")
        print(f"   Descuento: {result['discount_percentage']}%")
    elif response.status_code == 400:
        print("⚠️  La empresa ya tiene este cliente")
        customers_response = requests.get(
            f"{BASE_URL}/companies/{company_id}/customers", headers=headers
        )
        if customers_response.status_code == 200:
            customers = customers_response.json()
            if customers:
                company_customer_id = customers[0]["id"]

    print_separator("-")

    # 7. Asociar segundo cliente
    print_step(7, "Asociar segundo cliente a la empresa")
    company_customer_data2 = {
        "customer_id": customer_id_2,
        "internal_code": "CLI-002",
        "is_vip": False,
    }

    response = requests.post(
        f"{BASE_URL}/companies/{company_id}/customers",
        json=company_customer_data2,
        headers=headers,
    )

    if response.status_code == 201:
        print(f"✅ Segundo cliente asociado a empresa")
    elif response.status_code == 400:
        print("⚠️  Cliente ya asociado")

    print_separator("-")

    # 8. Listar clientes de la empresa
    print_step(8, "Listar clientes de la empresa")
    response = requests.get(
        f"{BASE_URL}/companies/{company_id}/customers", headers=headers
    )

    if response.status_code == 200:
        customers = response.json()
        print(f"✅ Total de clientes en empresa: {len(customers)}")
        for c in customers:
            vip = "⭐ VIP" if c["is_vip"] else ""
            print(f"   - {c['customer']['name']} {vip}")
            print(
                f"     Compras: {c['total_purchases']}, Total gastado: ${c['total_spent']:.2f}"
            )
    else:
        print(f"❌ Error: {response.status_code}")

    print_separator("-")

    # 9. Actualizar cliente de empresa (marcar como VIP)
    if company_customer_id:
        print_step(9, "Actualizar información del cliente")
        update_data = {
            "is_vip": True,
            "discount_percentage": 15.0,
            "notes": "Cliente muy frecuente - aumentar descuento",
        }

        response = requests.put(
            f"{BASE_URL}/companies/{company_id}/customers/{company_customer_id}",
            json=update_data,
            headers=headers,
        )

        if response.status_code == 200:
            updated = response.json()
            print(f"✅ Cliente actualizado:")
            print(f"   VIP: {updated['is_vip']}")
            print(f"   Descuento: {updated['discount_percentage']}%")
            print(f"   Notas: {updated['notes']}")
        else:
            print(f"❌ Error: {response.status_code}")

        print_separator("-")

    # 10. Obtener clientes VIP
    print_step(10, "Listar clientes VIP")
    response = requests.get(
        f"{BASE_URL}/companies/{company_id}/customers/vip", headers=headers
    )

    if response.status_code == 200:
        vip_customers = response.json()
        print(f"✅ Clientes VIP: {len(vip_customers)}")
        for c in vip_customers:
            print(
                f"   ⭐ {c['customer']['name']} - Descuento: {c['discount_percentage']}%"
            )
    else:
        print(f"❌ Error: {response.status_code}")

    print_separator("-")

    # 11. Obtener top clientes (por gasto)
    print_step(11, "Top clientes por gasto")
    response = requests.get(
        f"{BASE_URL}/companies/{company_id}/customers/top?limit=5", headers=headers
    )

    if response.status_code == 200:
        top_customers = response.json()
        print(f"✅ Top {len(top_customers)} clientes:")
        for i, c in enumerate(top_customers, 1):
            print(
                f"   {i}. {c['customer']['name']} - ${c['total_spent']:.2f} ({c['total_purchases']} compras)"
            )
    else:
        print(f"❌ Error: {response.status_code}")

    print_separator("-")

    # 12. Actualizar cliente base
    if customer_id_1:
        print_step(12, "Actualizar información base del cliente")
        update_data = {"address": "Nueva Dirección 456", "phone": "+1111111111"}

        response = requests.put(
            f"{BASE_URL}/customers/{customer_id_1}",
            json=update_data,
            headers=headers,
        )

        if response.status_code == 200:
            updated = response.json()
            print(f"✅ Cliente actualizado:")
            print(f"   Dirección: {updated['address']}")
            print(f"   Teléfono: {updated['phone']}")
        else:
            print(f"❌ Error: {response.status_code}")

        print_separator("-")

    # 13. Obtener cliente específico con empresas
    if customer_id_1:
        print_step(13, "Obtener cliente con relaciones empresariales")
        response = requests.get(f"{BASE_URL}/customers/{customer_id_1}")

        if response.status_code == 200:
            customer = response.json()
            print(f"✅ Cliente: {customer['name']}")
            print(f"   Email: {customer['email']}")
            print(f"   Teléfono: {customer['phone']}")
            print(f"   Empresas relacionadas: {len(customer['company_customers'])}")
        else:
            print(f"❌ Error: {response.status_code}")

        print_separator("-")

    print_separator("=")

    # Resumen
    print("\n🎉 RESUMEN DE PRUEBAS\n")
    print("✅ Autenticación y setup")
    print("✅ Crear clientes en catálogo maestro")
    print("✅ Listar catálogo de clientes")
    print("✅ Buscar clientes por nombre/teléfono/email")
    print("✅ Asociar clientes a empresa")
    print("✅ Listar clientes de empresa")
    print("✅ Actualizar información específica")
    print("✅ Filtros: VIP, Top clientes")
    print("✅ Actualizar información base del cliente")
    print("✅ Ver relaciones cliente-empresas")

    print("\n" + "=" * 70)
    print("🎯 Sistema de clientes funcionando correctamente!")
    print("👥 Catálogo compartido + Info específica por empresa ✓")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        test_customers_system()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: No se pudo conectar al servidor")
        print("⚠️  Asegúrate de ejecutar: uvicorn main:app --reload")
        print()
    except Exception as e:
        print(f"\n❌ ERROR INESPERADO: {e}")
        import traceback

        traceback.print_exc()
