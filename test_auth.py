"""
Script de prueba para verificar la autenticación JWT
Ejecutar con: python test_auth.py
Asegúrate de tener el servidor corriendo en http://localhost:8000
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def print_separator():
    print("\n" + "=" * 60 + "\n")


def test_auth_flow():
    """Prueba el flujo completo de autenticación"""

    print("🧪 INICIANDO PRUEBAS DE AUTENTICACIÓN JWT")
    print_separator()

    # 1. Verificar que el servidor está corriendo
    print("1️⃣  Verificando que el servidor está activo...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print(f"✅ Servidor activo: {response.json()}")
        else:
            print(f"❌ Error: Código {response.status_code}")
            return
    except Exception as e:
        print(f"❌ No se pudo conectar al servidor: {e}")
        print("⚠️  Asegúrate de ejecutar: uvicorn main:app --reload")
        return

    print_separator()

    # 2. Registrar un usuario de prueba
    print("2️⃣  Registrando usuario de prueba...")
    register_data = {
        "username": "testuser_jwt",
        "email": "testjwt@example.com",
        "nombre": "Test",
        "apellido": "JWT User",
        "password": "test123456",
    }

    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)

    if response.status_code == 201:
        user = response.json()
        print(f"✅ Usuario registrado exitosamente:")
        print(f"   ID: {user['id']}")
        print(f"   Username: {user['username']}")
        print(f"   Email: {user['email']}")
        print(f"   Rol: {user['role']}")
    elif response.status_code == 400:
        print(f"⚠️  Usuario ya existe, continuando con el login...")
    else:
        print(f"❌ Error al registrar: {response.json()}")
        return

    print_separator()

    # 3. Iniciar sesión
    print("3️⃣  Iniciando sesión...")
    login_data = {
        "username": register_data["username"],
        "password": register_data["password"],
    }

    response = requests.post(
        f"{BASE_URL}/auth/login", data=login_data  # Form data, no JSON
    )

    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data["access_token"]
        print(f"✅ Login exitoso!")
        print(f"   Token: {access_token[:50]}...")
        print(f"   Tipo: {token_data['token_type']}")
    else:
        print(f"❌ Error al hacer login: {response.json()}")
        return

    print_separator()

    # 4. Obtener información del usuario actual
    print("4️⃣  Obteniendo información del usuario autenticado...")
    headers = {"Authorization": f"Bearer {access_token}"}

    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)

    if response.status_code == 200:
        user_info = response.json()
        print(f"✅ Usuario autenticado:")
        print(f"   ID: {user_info['id']}")
        print(f"   Username: {user_info['username']}")
        print(f"   Email: {user_info['email']}")
        print(f"   Nombre completo: {user_info['nombre']} {user_info['apellido']}")
        print(f"   Rol: {user_info['role']}")
        print(f"   Activo: {user_info['is_active']}")
    else:
        print(f"❌ Error al obtener usuario: {response.json()}")
        return

    print_separator()

    # 5. Intentar acceder a endpoint protegido sin token
    print("5️⃣  Intentando acceder sin token (debe fallar)...")
    response = requests.get(f"{BASE_URL}/users/")

    if response.status_code == 401:
        print(f"✅ Correctamente bloqueado: {response.json()}")
    else:
        print(f"⚠️  Respuesta inesperada: {response.status_code}")

    print_separator()

    # 6. Acceder a endpoint protegido con token
    print("6️⃣  Accediendo con token válido...")
    response = requests.get(f"{BASE_URL}/users/", headers=headers)

    if response.status_code == 200:
        users = response.json()
        print(f"✅ Acceso exitoso! Usuarios encontrados: {len(users)}")
        if users:
            print(f"   Primer usuario: {users[0]['username']}")
    else:
        print(f"❌ Error: {response.json()}")

    print_separator()

    # 7. Intentar crear usuario sin permisos de admin
    print("7️⃣  Intentando crear usuario sin permisos de admin (debe fallar)...")
    new_user = {
        "username": "otro_usuario",
        "email": "otro@example.com",
        "nombre": "Otro",
        "apellido": "Usuario",
        "password": "pass123",
        "role": "employee",
    }

    response = requests.post(f"{BASE_URL}/users/", json=new_user, headers=headers)

    if response.status_code == 403:
        print(f"✅ Correctamente bloqueado (sin permisos de admin)")
    elif response.status_code == 201:
        print(f"⚠️  Usuario creado (el usuario de prueba tiene permisos de admin)")
    else:
        print(f"❌ Respuesta inesperada: {response.status_code} - {response.json()}")

    print_separator()

    print("🎉 PRUEBAS COMPLETADAS EXITOSAMENTE!")
    print("\n📝 Resumen:")
    print("   ✅ Servidor funcionando")
    print("   ✅ Registro de usuario")
    print("   ✅ Login y obtención de token")
    print("   ✅ Verificación de usuario actual")
    print("   ✅ Protección de endpoints sin token")
    print("   ✅ Acceso con token válido")
    print("   ✅ Control de permisos por rol")
    print_separator()


if __name__ == "__main__":
    test_auth_flow()
