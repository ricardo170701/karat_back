from sqlalchemy.orm import Session
from app.models import Company, SubscriptionPlan, PlanFeature, User
from app.schemas import (
    CompanyCreate,
    CompanyUpdate,
    SubscriptionPlanCreate,
    SubscriptionPlanUpdate,
    PlanFeatureCreate,
)
from typing import List, Optional

# ========== OPERACIONES CRUD PARA EMPRESAS ==========


def get_company(db: Session, company_id: int) -> Optional[Company]:
    """Obtener una empresa por su ID"""
    return db.query(Company).filter(Company.id == company_id).first()


def get_company_by_email(db: Session, email: str) -> Optional[Company]:
    """Obtener una empresa por su email"""
    return db.query(Company).filter(Company.email == email).first()


def get_companies(db: Session, skip: int = 0, limit: int = 100) -> List[Company]:
    """Obtener lista de empresas con paginación"""
    return db.query(Company).offset(skip).limit(limit).all()


def create_company(db: Session, company: CompanyCreate) -> Company:
    """Crear una nueva empresa"""
    db_company = Company(
        name=company.name,
        description=company.description,
        email=company.email,
        phone=company.phone,
        address=company.address,
        website=company.website,
        subscription_plan_id=company.subscription_plan_id,
    )
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company


def update_company(
    db: Session, company_id: int, company_update: CompanyUpdate
) -> Optional[Company]:
    """Actualizar una empresa existente"""
    db_company = db.query(Company).filter(Company.id == company_id).first()
    if db_company:
        update_data = company_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_company, field, value)
        db.commit()
        db.refresh(db_company)
    return db_company


def delete_company(db: Session, company_id: int) -> bool:
    """Eliminar una empresa"""
    db_company = db.query(Company).filter(Company.id == company_id).first()
    if db_company:
        db.delete(db_company)
        db.commit()
        return True
    return False


# ========== OPERACIONES CRUD PARA PLANES DE SUSCRIPCIÓN ==========


def get_subscription_plan(db: Session, plan_id: int) -> Optional[SubscriptionPlan]:
    """Obtener un plan de suscripción por su ID"""
    return db.query(SubscriptionPlan).filter(SubscriptionPlan.id == plan_id).first()


def get_subscription_plan_by_type(
    db: Session, plan_type: str
) -> Optional[SubscriptionPlan]:
    """Obtener un plan de suscripción por su tipo"""
    return (
        db.query(SubscriptionPlan)
        .filter(SubscriptionPlan.plan_type == plan_type)
        .first()
    )


def get_subscription_plans(
    db: Session, skip: int = 0, limit: int = 100
) -> List[SubscriptionPlan]:
    """Obtener lista de planes de suscripción"""
    return db.query(SubscriptionPlan).offset(skip).limit(limit).all()


def create_subscription_plan(
    db: Session, plan: SubscriptionPlanCreate
) -> SubscriptionPlan:
    """Crear un nuevo plan de suscripción"""
    db_plan = SubscriptionPlan(
        name=plan.name,
        plan_type=plan.plan_type,
        description=plan.description,
        price=plan.price,
        max_users=plan.max_users,
        max_projects=plan.max_projects,
        storage_gb=plan.storage_gb,
        is_active=plan.is_active,
    )
    db.add(db_plan)
    db.commit()
    db.refresh(db_plan)

    # Crear las características del plan
    for feature in plan.features:
        db_feature = PlanFeature(
            plan_id=db_plan.id,
            feature_name=feature.feature_name,
            feature_description=feature.feature_description,
            is_included=feature.is_included,
            limit_value=feature.limit_value,
        )
        db.add(db_feature)

    db.commit()
    db.refresh(db_plan)
    return db_plan


def update_subscription_plan(
    db: Session, plan_id: int, plan_update: SubscriptionPlanUpdate
) -> Optional[SubscriptionPlan]:
    """Actualizar un plan de suscripción existente"""
    db_plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == plan_id).first()
    if db_plan:
        update_data = plan_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_plan, field, value)
        db.commit()
        db.refresh(db_plan)
    return db_plan


def delete_subscription_plan(db: Session, plan_id: int) -> bool:
    """Eliminar un plan de suscripción"""
    db_plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == plan_id).first()
    if db_plan:
        db.delete(db_plan)
        db.commit()
        return True
    return False


# ========== OPERACIONES PARA CARACTERÍSTICAS DE PLANES ==========


def get_plan_features(db: Session, plan_id: int) -> List[PlanFeature]:
    """Obtener características de un plan específico"""
    return db.query(PlanFeature).filter(PlanFeature.plan_id == plan_id).all()


def get_plan_feature(db: Session, feature_id: int) -> Optional[PlanFeature]:
    """Obtener una característica específica por ID"""
    return db.query(PlanFeature).filter(PlanFeature.id == feature_id).first()


def create_plan_feature(
    db: Session, plan_id: int, feature: PlanFeatureCreate
) -> PlanFeature:
    """Crear una nueva característica para un plan"""
    db_feature = PlanFeature(
        plan_id=plan_id,
        feature_name=feature.feature_name,
        feature_description=feature.feature_description,
        is_included=feature.is_included,
        limit_value=feature.limit_value,
    )
    db.add(db_feature)
    db.commit()
    db.refresh(db_feature)
    return db_feature


def update_plan_feature(
    db: Session, feature_id: int, feature_update: PlanFeatureCreate
) -> Optional[PlanFeature]:
    """Actualizar una característica existente de un plan"""
    db_feature = db.query(PlanFeature).filter(PlanFeature.id == feature_id).first()
    if db_feature:
        update_data = feature_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_feature, field, value)
        db.commit()
        db.refresh(db_feature)
    return db_feature


def delete_plan_feature(db: Session, feature_id: int) -> bool:
    """Eliminar una característica de un plan"""
    db_feature = db.query(PlanFeature).filter(PlanFeature.id == feature_id).first()
    if db_feature:
        db.delete(db_feature)
        db.commit()
        return True
    return False
