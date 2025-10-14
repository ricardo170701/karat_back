"""
Script para inicializar empresas de prueba/demo
Ejecutar con: python scripts/init_demo_companies.py

Crea 5 empresas con diferentes caracteristicas:
- Diferentes planes de suscripcion (FREE, ESENCIAL, PRO)
- Diferentes sectores comerciales
- Diferentes tamaños
"""

import sys
import os

# Agregar el directorio raiz al PYTHONPATH para importar app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import SessionLocal
from app.models import Company, SubscriptionPlan, PlanType


def init_demo_companies():
    """Crear empresas demo con diferentes caracteristicas"""
    db = SessionLocal()

    try:
        print("")
        print("=" * 70)
        print("INICIALIZANDO EMPRESAS DEMO")
        print("=" * 70)
        print("")

        # Obtener los planes de suscripcion disponibles
        all_plans = db.query(SubscriptionPlan).filter(
            SubscriptionPlan.is_active == True
        ).all()
        
        if not all_plans:
            print("ERROR: No hay planes de suscripcion activos en la base de datos.")
            print("Ejecuta primero: python scripts/init_subscription_plans.py")
            return
        
        # Intentar obtener planes por tipo, o usar los disponibles
        plan_free = db.query(SubscriptionPlan).filter(
            SubscriptionPlan.plan_type == PlanType.FREE
        ).first() or all_plans[0]
        
        plan_esencial = db.query(SubscriptionPlan).filter(
            SubscriptionPlan.plan_type == PlanType.ESENCIAL
        ).first() or all_plans[0]
        
        plan_pro = db.query(SubscriptionPlan).filter(
            SubscriptionPlan.plan_type == PlanType.PRO
        ).first() or all_plans[0]
        
        print(f"Planes disponibles: {len(all_plans)}")
        print(f"   - Plan FREE/Pequeño: {plan_free.name} (ID: {plan_free.id})")
        print(f"   - Plan ESENCIAL/Mediano: {plan_esencial.name} (ID: {plan_esencial.id})")
        print(f"   - Plan PRO/Grande: {plan_pro.name} (ID: {plan_pro.id})")
        print("")

        # Definir las empresas demo
        companies_data = [
            {
                "name": "Arepera La Catira",
                "description": "Restaurante tradicional venezolano especializado en arepas y comida criolla",
                "email": "contacto@lacatira.com",
                "phone": "+58412-1234567",
                "address": "Av. Principal de Las Mercedes, Caracas, Venezuela",
                "subscription_plan_id": plan_free.id,
                "is_active": True,
                "sector": "Restaurante / Comida Rapida",
                "size": "Pequeña (1-10 empleados)"
            },
            {
                "name": "TechStore Venezuela",
                "description": "Tienda de tecnologia y electronica con presencia en todo el pais",
                "email": "ventas@techstore.ve",
                "phone": "+58424-9876543",
                "address": "Centro Comercial Sambil, Nivel 2, Caracas",
                "subscription_plan_id": plan_esencial.id,
                "is_active": True,
                "sector": "Tecnologia / Electronica",
                "size": "Mediana (11-50 empleados)"
            },
            {
                "name": "Farmacia Salud Total",
                "description": "Cadena de farmacias con 15 sucursales en el area metropolitana",
                "email": "info@saludtotal.com",
                "phone": "+58212-5551234",
                "address": "Av. Francisco de Miranda, Torre Empresarial, Piso 8",
                "subscription_plan_id": plan_pro.id,
                "is_active": True,
                "sector": "Salud / Farmacia",
                "size": "Grande (51-200 empleados)"
            },
            {
                "name": "Boutique Elegancia",
                "description": "Tienda de ropa y accesorios de moda para damas y caballeros",
                "email": "ventas@elegancia.com",
                "phone": "+58414-7778888",
                "address": "C.C. El Recreo, Local 145, Sabana Grande",
                "subscription_plan_id": plan_esencial.id,
                "is_active": True,
                "sector": "Moda / Retail",
                "size": "Pequeña (1-10 empleados)"
            },
            {
                "name": "AutoRepuestos El Mecanico",
                "description": "Venta de repuestos automotrices y servicios de mecanica",
                "email": "contacto@elmecanico.com",
                "phone": "+58426-3334444",
                "address": "Autopista Francisco Fajardo, Km 12, Caracas",
                "subscription_plan_id": plan_free.id,
                "is_active": True,
                "sector": "Automotriz / Repuestos",
                "size": "Pequeña (1-10 empleados)"
            },
        ]

        created_count = 0
        existing_count = 0

        for company_data in companies_data:
            # Verificar si la empresa ya existe
            existing = db.query(Company).filter(
                Company.name == company_data["name"]
            ).first()

            if existing:
                print(f"ATENCION: Empresa '{company_data['name']}' ya existe")
                existing_count += 1
                continue

            # Crear la empresa
            sector = company_data.pop("sector")
            size = company_data.pop("size")
            
            company = Company(**company_data)
            db.add(company)
            db.flush()  # Para obtener el ID
            
            created_count += 1
            
            # Obtener el nombre del plan
            plan = db.query(SubscriptionPlan).filter(
                SubscriptionPlan.id == company_data["subscription_plan_id"]
            ).first()
            
            print(f"[OK] Empresa creada: {company.name}")
            print(f"     Plan: {plan.name}")
            print(f"     Sector: {sector}")
            print(f"     Tamaño: {size}")
            print(f"     Email: {company.email}")
            print(f"     ID: {company.id}")
            print("")

        db.commit()

        print("=" * 70)
        print("Inicializacion completada!")
        print(f"   [OK] Empresas creadas: {created_count}")
        print(f"   [INFO] Empresas existentes: {existing_count}")
        print("")
        
        # Mostrar resumen de empresas por plan
        print("Resumen por Plan de Suscripcion:")
        count_free = db.query(Company).filter(
            Company.subscription_plan_id == plan_free.id
        ).count()
        count_esencial = db.query(Company).filter(
            Company.subscription_plan_id == plan_esencial.id
        ).count()
        count_pro = db.query(Company).filter(
            Company.subscription_plan_id == plan_pro.id
        ).count()
        
        print(f"   Plan FREE: {count_free} empresas")
        print(f"   Plan ESENCIAL: {count_esencial} empresas")
        print(f"   Plan PRO: {count_pro} empresas")
        print("")
        print("=" * 70)
        print("")
        print("Puedes ver estas empresas en:")
        print("   GET http://localhost:8000/companies/")
        print("")
        print("O en Swagger UI:")
        print("   http://localhost:8000/docs")
        print("")

    except Exception as e:
        print(f"\nERROR durante la inicializacion: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_demo_companies()

