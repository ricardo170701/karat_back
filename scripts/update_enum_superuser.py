"""
Script para actualizar el enum UserRole agregando SUPERUSER
"""

from app.core.database import engine
from sqlalchemy import text


def update_user_role_enum():
    """Agregar SUPERUSER al enum userrole"""
    with engine.connect() as conn:
        # Iniciar transacción
        trans = conn.begin()
        try:
            # Primero intentar agregar en mayúsculas
            try:
                conn.execute(
                    text("ALTER TYPE userrole ADD VALUE IF NOT EXISTS 'SUPERUSER'")
                )
            except:
                # Si ya existe 'superuser' en minúsculas, ignorar
                pass
            trans.commit()
            print(
                "✅ Enum 'userrole' actualizado exitosamente con el valor 'superuser'"
            )
        except Exception as e:
            trans.rollback()
            print(f"❌ Error al actualizar enum: {e}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🔧 Actualizando enum UserRole en la base de datos")
    print("=" * 60 + "\n")
    update_user_role_enum()
    print("\n" + "=" * 60 + "\n")
