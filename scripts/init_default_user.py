"""
Script para crear usuario por defecto para desarrollo/testing
Ejecutar con: python scripts/init_default_user.py
"""

from app.core.database import SessionLocal
from app.models import User, UserRole, Company, SubscriptionPlan
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash de contraseña"""
    return pwd_context.hash(password)


def get_user_by_username(db, username: str):
    """Obtener usuario por username"""
    return db.query(User).filter(User.username == username).first()


def create_default_user():
    """Crear usuario por defecto para desarrollo"""
    db = SessionLocal()
    
    try:
        print("🔄 Inicializando usuario por defecto...")
        print("=" * 70)
        
        # Verificar si ya existe
        existing_user = get_user_by_username(db, username="admin")
        if existing_user:
            print("⚠️  Usuario 'admin' ya existe")
            print(f"   Username: admin")
            print(f"   Email: {existing_user.email}")
            print(f"   Role: {existing_user.role.value}")
            print(f"   Company ID: {existing_user.company_id}")
            print("=" * 70)
            return
        
        # Obtener una empresa (o crear una de prueba)
        company = db.query(Company).first()
        if not company:
            # Obtener plan FREE
            plan = db.query(SubscriptionPlan).filter(
                SubscriptionPlan.name == "Free"
            ).first()
            
            if not plan:
                print("❌ No hay planes de suscripción. Ejecuta primero:")
                print("   python scripts/init_subscription_plans.py")
                print("=" * 70)
                return
            
            # Crear empresa de prueba
            company = Company(
                name="Empresa Demo",
                description="Empresa de prueba para desarrollo",
                email="demo@karat.com",
                phone="+58412000000",
                address="Caracas, Venezuela",
                subscription_plan_id=plan.id,
                is_active=True
            )
            db.add(company)
            db.commit()
            db.refresh(company)
            print(f"✅ Empresa de prueba creada: {company.name} (ID: {company.id})")
        
        # Crear usuario admin
        user = User(
            username="admin",
            email="admin@karat.com",
            nombre="Admin",
            apellido="Karat",
            hashed_password=hash_password("admin123"),
            company_id=company.id,
            role=UserRole.OWNER,
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        print("")
        print("=" * 70)
        print("✅ USUARIO POR DEFECTO CREADO EXITOSAMENTE")
        print("=" * 70)
        print("")
        print("📋 Credenciales:")
        print(f"   Username: admin")
        print(f"   Password: admin123")
        print(f"   Email: admin@karat.com")
        print(f"   Role: {user.role.value}")
        print(f"   Company: {company.name} (ID: {company.id})")
        print("")
        print("=" * 70)
        print("🔐 Para hacer login (curl):")
        print("")
        print('   curl -X POST "http://localhost:8000/auth/login" \\')
        print('     -H "Content-Type: application/x-www-form-urlencoded" \\')
        print('     -d "username=admin&password=admin123"')
        print("")
        print("=" * 70)
        print("🔐 Para hacer login (JavaScript/Fetch):")
        print("")
        print("   const formData = new URLSearchParams();")
        print("   formData.append('username', 'admin');")
        print("   formData.append('password', 'admin123');")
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
        print("✨ Usuario listo para consumir la API")
        print("")
        
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    create_default_user()

