"""
Script para crear SUPERADMIN por defecto
Ejecutar con: python scripts/init_superadmin.py

El SUPERADMIN es un usuario especial que:
- NO pertenece a ninguna empresa (company_id = NULL)
- Tiene acceso total a todas las empresas y recursos
- Puede crear, editar y eliminar cualquier cosa en el sistema
"""

import sys
import os

# Agregar el directorio raíz al PYTHONPATH para importar app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import SessionLocal
from app.models import User, UserRole
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash de contraseña"""
    return pwd_context.hash(password)


def get_user_by_username(db, username: str):
    """Obtener usuario por username"""
    return db.query(User).filter(User.username == username).first()


def create_superadmin():
    """Crear SUPERADMIN por defecto"""
    db = SessionLocal()

    try:
        print("")
        print("=" * 70)
        print("INICIALIZANDO SUPERADMIN")
        print("=" * 70)
        print("")

        # Verificar si ya existe
        existing_user = get_user_by_username(db, username="superadmin")
        if existing_user:
            print("ATENCION: SUPERADMIN ya existe")
            print(f"   Username: {existing_user.username}")
            print(f"   Email: {existing_user.email}")
            print(f"   Role: {existing_user.role.value}")
            print(f"   Company ID: {existing_user.company_id} (NULL = sin empresa)")
            print("")
            print("=" * 70)
            return

        # Crear SUPERADMIN sin empresa (company_id = NULL)
        superadmin = User(
            username="superadmin",
            email="superadmin@karat.com",
            nombre="Super",
            apellido="Admin",
            hashed_password=hash_password("SuperAdmin2024!"),
            company_id=None,  # NULL - No pertenece a ninguna empresa
            role=UserRole.SUPERUSER,
            is_active=True,
        )
        db.add(superadmin)
        db.commit()
        db.refresh(superadmin)

        print("")
        print("=" * 70)
        print("SUPERADMIN CREADO EXITOSAMENTE")
        print("=" * 70)
        print("")
        print("Credenciales del SUPERADMIN:")
        print("")
        print(f"   Username: superadmin")
        print(f"   Password: SuperAdmin2024!")
        print(f"   Email: superadmin@karat.com")
        print(f"   Role: {superadmin.role.value}")
        print(f"   Company: Ninguna (acceso a TODAS las empresas)")
        print("")
        print("=" * 70)
        print("PERMISOS DEL SUPERADMIN:")
        print("=" * 70)
        print("")
        print("   [OK] Crear, editar y eliminar empresas")
        print("   [OK] Crear, editar y eliminar usuarios de cualquier empresa")
        print("   [OK] Ver y modificar productos de cualquier empresa")
        print("   [OK] Ver y modificar clientes de cualquier empresa")
        print("   [OK] Ver y modificar ventas de cualquier empresa")
        print("   [OK] Ver reportes de cualquier empresa")
        print("   [OK] Gestionar planes de suscripcion")
        print("   [OK] Acceso total al sistema")
        print("")
        print("=" * 70)
        print("Para hacer login (curl):")
        print("")
        print('   curl -X POST "http://localhost:8000/auth/login" \\')
        print('     -H "Content-Type: application/x-www-form-urlencoded" \\')
        print('     -d "username=superadmin&password=SuperAdmin2024!"')
        print("")
        print("=" * 70)
        print("Para hacer login (JavaScript/Fetch):")
        print("")
        print("   const formData = new URLSearchParams();")
        print("   formData.append('username', 'superadmin');")
        print("   formData.append('password', 'SuperAdmin2024!');")
        print("")
        print("   const response = await fetch('http://localhost:8000/auth/login', {")
        print("     method: 'POST',")
        print("     headers: { 'Content-Type': 'application/x-www-form-urlencoded' },")
        print("     body: formData")
        print("   });")
        print("")
        print("   const { access_token } = await response.json();")
        print("")
        print("=" * 70)
        print("")
        print("IMPORTANTE: En produccion, cambia esta contraseña!")
        print("")

    except Exception as e:
        print(f"\nERROR: {e}\n")
        db.rollback()
        import traceback

        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    create_superadmin()
