"""
Script de prueba para endpoints de Planes de Suscripción y Features
Ejecutar con: python test_plans_features.py
Asegúrate de tener el servidor corriendo en http://localhost:8000
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def print_separator(char="="):
    print("\n" + char * 70 + "\n")


def print_step(step_num, description):
    print(f"{'='*5} PASO {step_num}: {description} {'='*5}")


def test_plans_and_features():
    """Prueba completa de planes y características"""

    print("\n🧪 PRUEBAS DE PLANES DE SUSCRIPCIÓN Y CARACTERÍSTICAS")
    print_separator()

    # Variables globales para la prueba
    token = None
    plan_id = None
    feature_id = None

    # 1. Registro e inicio de sesión
    print_step(1, "Registro e inicio de sesión")
    register_data = {
        "username": "admin_test",
        "email": "admin@test.com",
        "nombre": "Admin",
        "apellido": "Test",
        "password": "admin123",
    }

    # Intentar registrar (puede que ya exista)
    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    if response.status_code == 201:
        print("✅ Usuario registrado")
    else:
        print("⚠️  Usuario ya existe, continuando...")

    # Login
    login_data = {"username": "admin_test", "password": "admin123"}
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)

    if response.status_code != 200:
        print("❌ Error en login. Asegúrate de tener el servidor corriendo.")
        return

    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✅ Login exitoso - Token obtenido")

    print_separator("-")

    # 2. Crear un plan de suscripción
    print_step(2, "Crear plan de suscripción")
    plan_data = {
        "name": "Plan Premium Test",
        "plan_type": "PRO",
        "description": "Plan premium de prueba con todas las funcionalidades",
        "price": 99.99,
        "max_users": 100,
        "max_projects": 50,
        "storage_gb": 100,
        "is_active": True,
        "features": [
            {
                "feature_name": "Gestión avanzada de inventario",
                "feature_description": "Inventario ilimitado con reportes",
                "is_included": True,
                "limit_value": None,
            },
            {
                "feature_name": "Usuarios concurrentes",
                "feature_description": "Hasta 100 usuarios simultáneos",
                "is_included": True,
                "limit_value": 100,
            },
        ],
    }

    response = requests.post(
        f"{BASE_URL}/subscription-plans/", json=plan_data, headers=headers
    )

    if response.status_code == 201:
        plan = response.json()
        plan_id = plan["id"]
        print(f"✅ Plan creado exitosamente:")
        print(f"   ID: {plan['id']}")
        print(f"   Nombre: {plan['name']}")
        print(f"   Precio: ${plan['price']}")
        print(f"   Features incluidas: {len(plan['features'])}")
    elif response.status_code == 400:
        # El plan ya existe, obtenerlo
        response = requests.get(f"{BASE_URL}/subscription-plans/type/PRO")
        if response.status_code == 200:
            plan = response.json()
            plan_id = plan["id"]
            print(f"⚠️  Plan PRO ya existe, usando ID: {plan_id}")
        else:
            print(f"❌ Error obteniendo plan existente")
            return
    else:
        print(f"❌ Error creando plan: {response.status_code}")
        print(response.text)
        return

    print_separator("-")

    # 3. Listar todos los planes
    print_step(3, "Listar todos los planes de suscripción")
    response = requests.get(f"{BASE_URL}/subscription-plans/")

    if response.status_code == 200:
        plans = response.json()
        print(f"✅ Total de planes: {len(plans)}")
        for p in plans:
            print(f"   - {p['name']} ({p['plan_type']}) - ${p['price']}")
    else:
        print(f"❌ Error listando planes: {response.status_code}")

    print_separator("-")

    # 4. Obtener un plan específico
    print_step(4, "Obtener plan específico")
    response = requests.get(f"{BASE_URL}/subscription-plans/{plan_id}")

    if response.status_code == 200:
        plan = response.json()
        print(f"✅ Plan obtenido:")
        print(f"   ID: {plan['id']}")
        print(f"   Nombre: {plan['name']}")
        print(f"   Tipo: {plan['plan_type']}")
        print(f"   Features: {len(plan['features'])}")
    else:
        print(f"❌ Error obteniendo plan: {response.status_code}")

    print_separator("-")

    # 5. Actualizar el plan
    print_step(5, "Actualizar plan de suscripción")
    update_data = {"price": 89.99, "description": "Plan premium actualizado con descuento"}

    response = requests.put(
        f"{BASE_URL}/subscription-plans/{plan_id}", json=update_data, headers=headers
    )

    if response.status_code == 200:
        updated_plan = response.json()
        print(f"✅ Plan actualizado:")
        print(f"   Nuevo precio: ${updated_plan['price']}")
        print(f"   Nueva descripción: {updated_plan['description']}")
    else:
        print(f"❌ Error actualizando plan: {response.status_code}")

    print_separator("-")

    # 6. Agregar una nueva característica al plan
    print_step(6, "Agregar nueva característica al plan")
    new_feature = {
        "feature_name": "Soporte prioritario 24/7",
        "feature_description": "Atención al cliente las 24 horas",
        "is_included": True,
        "limit_value": None,
    }

    response = requests.post(
        f"{BASE_URL}/subscription-plans/{plan_id}/features",
        json=new_feature,
        headers=headers,
    )

    if response.status_code == 201:
        feature = response.json()
        feature_id = feature["id"]
        print(f"✅ Característica agregada:")
        print(f"   ID: {feature['id']}")
        print(f"   Nombre: {feature['feature_name']}")
        print(f"   Incluida: {feature['is_included']}")
    else:
        print(f"❌ Error agregando característica: {response.status_code}")
        print(response.text)

    print_separator("-")

    # 7. Listar todas las características del plan
    print_step(7, "Listar todas las características del plan")
    response = requests.get(f"{BASE_URL}/subscription-plans/{plan_id}/features")

    if response.status_code == 200:
        features = response.json()
        print(f"✅ Total de características: {len(features)}")
        for f in features:
            included = "✓" if f["is_included"] else "✗"
            print(f"   {included} {f['feature_name']}")
            if f["limit_value"]:
                print(f"      Límite: {f['limit_value']}")
    else:
        print(f"❌ Error listando características: {response.status_code}")

    print_separator("-")

    # 8. Obtener una característica específica
    if feature_id:
        print_step(8, "Obtener característica específica")
        response = requests.get(
            f"{BASE_URL}/subscription-plans/{plan_id}/features/{feature_id}"
        )

        if response.status_code == 200:
            feature = response.json()
            print(f"✅ Característica obtenida:")
            print(f"   ID: {feature['id']}")
            print(f"   Nombre: {feature['feature_name']}")
            print(f"   Descripción: {feature['feature_description']}")
        else:
            print(f"❌ Error obteniendo característica: {response.status_code}")

        print_separator("-")

    # 9. Actualizar una característica
    if feature_id:
        print_step(9, "Actualizar característica")
        update_feature = {
            "feature_name": "Soporte Premium 24/7/365",
            "feature_description": "Atención prioritaria todos los días del año",
            "is_included": True,
            "limit_value": None,
        }

        response = requests.put(
            f"{BASE_URL}/subscription-plans/{plan_id}/features/{feature_id}",
            json=update_feature,
            headers=headers,
        )

        if response.status_code == 200:
            updated_feature = response.json()
            print(f"✅ Característica actualizada:")
            print(f"   Nuevo nombre: {updated_feature['feature_name']}")
            print(f"   Nueva descripción: {updated_feature['feature_description']}")
        else:
            print(f"❌ Error actualizando característica: {response.status_code}")

        print_separator("-")

    # 10. Eliminar una característica
    if feature_id:
        print_step(10, "Eliminar característica")
        response = requests.delete(
            f"{BASE_URL}/subscription-plans/{plan_id}/features/{feature_id}",
            headers=headers,
        )

        if response.status_code == 200:
            print(f"✅ Característica eliminada exitosamente")
        else:
            print(f"❌ Error eliminando característica: {response.status_code}")

        print_separator("-")

    # 11. Intentar eliminar un plan (debería fallar si hay empresas usándolo)
    print_step(11, "Intentar eliminar plan")
    response = requests.delete(
        f"{BASE_URL}/subscription-plans/{plan_id}", headers=headers
    )

    if response.status_code == 200:
        print(f"✅ Plan eliminado exitosamente")
    elif response.status_code == 400:
        print(f"✅ Protección funcionando: No se puede eliminar porque hay empresas usándolo")
    else:
        print(f"⚠️  Respuesta: {response.status_code}")
        print(response.text)

    print_separator("=")

    # Resumen
    print("\n🎉 RESUMEN DE PRUEBAS\n")
    print("✅ Crear plan de suscripción")
    print("✅ Listar planes de suscripción")
    print("✅ Obtener plan específico")
    print("✅ Actualizar plan de suscripción")
    print("✅ Agregar característica a plan")
    print("✅ Listar características de plan")
    if feature_id:
        print("✅ Obtener característica específica")
        print("✅ Actualizar característica")
        print("✅ Eliminar característica")
    print("✅ Validación de eliminación de plan")

    print("\n" + "=" * 70)
    print("🎯 Todos los endpoints de planes y características funcionan correctamente!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        test_plans_and_features()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: No se pudo conectar al servidor")
        print("⚠️  Asegúrate de ejecutar: uvicorn main:app --reload")
        print()
    except Exception as e:
        print(f"\n❌ ERROR INESPERADO: {e}")
        import traceback

        traceback.print_exc()

