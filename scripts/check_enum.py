"""
Verificar valores del enum userrole en PostgreSQL
"""

from app.core.database import engine
from sqlalchemy import text


def check_enum_values():
    """Ver los valores del enum"""
    with engine.connect() as conn:
        result = conn.execute(
            text(
                "SELECT enumlabel FROM pg_enum WHERE enumtypid = 'userrole'::regtype ORDER BY enumsortorder"
            )
        )
        values = [row[0] for row in result]
        print(f"Valores del enum 'userrole' en PostgreSQL: {values}")
        return values


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🔍 Verificando enum UserRole")
    print("=" * 60 + "\n")
    check_enum_values()
    print("\n" + "=" * 60 + "\n")
