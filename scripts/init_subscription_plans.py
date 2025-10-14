#!/usr/bin/env python3
"""
Script para inicializar los planes de suscripción por defecto
"""

import sys
import os

# Agregar el directorio raíz al PYTHONPATH para importar app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models import Base, SubscriptionPlan, PlanFeature, PlanType
from app.crud.crud_companies import create_subscription_plan
from app.schemas import SubscriptionPlanCreate, PlanFeatureCreate


def create_default_plans():
    """Crear los planes de suscripción por defecto"""

    # Crear las tablas si no existen
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Verificar si ya existen planes
        existing_plans = db.query(SubscriptionPlan).count()
        if existing_plans > 0:
            print("Los planes de suscripcion ya existen")
            return

        # ========== PLAN FREE ==========
        free_plan = SubscriptionPlanCreate(
            name="Plan Gratuito",
            plan_type=PlanType.FREE,
            description="Plan básico para pequeñas empresas o pruebas",
            price=0.0,
            max_users=5,
            max_projects=3,
            storage_gb=1,
            is_active=True,
            features=[
                PlanFeatureCreate(
                    feature_name="Gestión básica de usuarios",
                    feature_description="Hasta 5 usuarios en la empresa",
                    is_included=True,
                    limit_value=5,
                ),
                PlanFeatureCreate(
                    feature_name="Proyectos básicos",
                    feature_description="Hasta 3 proyectos simultáneos",
                    is_included=True,
                    limit_value=3,
                ),
                PlanFeatureCreate(
                    feature_name="Almacenamiento básico",
                    feature_description="1 GB de almacenamiento",
                    is_included=True,
                    limit_value=1,
                ),
                PlanFeatureCreate(
                    feature_name="Soporte por email",
                    feature_description="Soporte básico por correo electrónico",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Reportes básicos",
                    feature_description="Reportes simples de actividad",
                    is_included=True,
                ),
            ],
        )

        # ========== PLAN ESENCIAL ==========
        esencial_plan = SubscriptionPlanCreate(
            name="Plan Esencial",
            plan_type=PlanType.ESENCIAL,
            description="Plan intermedio para empresas en crecimiento",
            price=29.99,
            max_users=25,
            max_projects=15,
            storage_gb=10,
            is_active=True,
            features=[
                PlanFeatureCreate(
                    feature_name="Gestión avanzada de usuarios",
                    feature_description="Hasta 25 usuarios en la empresa",
                    is_included=True,
                    limit_value=25,
                ),
                PlanFeatureCreate(
                    feature_name="Proyectos ilimitados",
                    feature_description="Hasta 15 proyectos simultáneos",
                    is_included=True,
                    limit_value=15,
                ),
                PlanFeatureCreate(
                    feature_name="Almacenamiento ampliado",
                    feature_description="10 GB de almacenamiento",
                    is_included=True,
                    limit_value=10,
                ),
                PlanFeatureCreate(
                    feature_name="Soporte prioritario",
                    feature_description="Soporte prioritario por email y chat",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Reportes avanzados",
                    feature_description="Reportes detallados y análisis",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Integración con APIs",
                    feature_description="Acceso a APIs para integraciones",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Backup automático",
                    feature_description="Respaldo automático diario",
                    is_included=True,
                ),
            ],
        )

        # ========== PLAN PRO ==========
        pro_plan = SubscriptionPlanCreate(
            name="Plan Profesional",
            plan_type=PlanType.PRO,
            description="Plan completo para empresas grandes",
            price=99.99,
            max_users=None,  # Ilimitado
            max_projects=None,  # Ilimitado
            storage_gb=100,
            is_active=True,
            features=[
                PlanFeatureCreate(
                    feature_name="Usuarios ilimitados",
                    feature_description="Sin límite de usuarios en la empresa",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Proyectos ilimitados",
                    feature_description="Sin límite de proyectos",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Almacenamiento premium",
                    feature_description="100 GB de almacenamiento",
                    is_included=True,
                    limit_value=100,
                ),
                PlanFeatureCreate(
                    feature_name="Soporte 24/7",
                    feature_description="Soporte 24/7 por teléfono, email y chat",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Reportes personalizados",
                    feature_description="Reportes completamente personalizables",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="APIs avanzadas",
                    feature_description="Acceso completo a todas las APIs",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Backup en tiempo real",
                    feature_description="Respaldo en tiempo real y recuperación",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Análisis avanzado",
                    feature_description="Herramientas de análisis y BI",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="Integración SSO",
                    feature_description="Integración con sistemas SSO",
                    is_included=True,
                ),
                PlanFeatureCreate(
                    feature_name="SLA garantizado",
                    feature_description="99.9% de tiempo de actividad garantizado",
                    is_included=True,
                ),
            ],
        )

        # Crear los planes
        print("Creando planes de suscripcion...")

        free_plan_db = create_subscription_plan(db, free_plan)
        print(f"Plan FREE creado: {free_plan_db.name}")

        esencial_plan_db = create_subscription_plan(db, esencial_plan)
        print(f"Plan ESENCIAL creado: {esencial_plan_db.name}")

        pro_plan_db = create_subscription_plan(db, pro_plan)
        print(f"Plan PRO creado: {pro_plan_db.name}")

        print("\nTodos los planes de suscripcion han sido creados exitosamente!")

    except Exception as e:
        print(f"Error al crear los planes: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    create_default_plans()
