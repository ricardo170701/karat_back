"""
Modelos de Empresa y Suscripciones
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .base import Base, PlanType


class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # free, esencial, pro
    plan_type = Column(Enum(PlanType), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Float, default=0.0, nullable=False)  # Precio mensual
    max_users = Column(Integer, nullable=True)  # Límite de usuarios (null = ilimitado)
    max_projects = Column(Integer, nullable=True)  # Límite de proyectos
    storage_gb = Column(Integer, nullable=True)  # Almacenamiento en GB
    is_active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    features = relationship(
        "PlanFeature", back_populates="plan", cascade="all, delete-orphan"
    )
    companies = relationship("Company", back_populates="subscription_plan")

    def __repr__(self):
        return f"<SubscriptionPlan(id={self.id}, name='{self.name}', type='{self.plan_type.value}')>"


class PlanFeature(Base):
    __tablename__ = "plan_features"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("subscription_plans.id"), nullable=False)
    feature_name = Column(String(100), nullable=False)  # Ej: "Gestión de inventario"
    feature_description = Column(Text, nullable=True)
    is_included = Column(
        Boolean, default=True, nullable=False
    )  # Si está incluido en el plan
    limit_value = Column(
        Integer, nullable=True
    )  # Límite específico (ej: 100 productos)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    plan = relationship("SubscriptionPlan", back_populates="features")

    def __repr__(self):
        return f"<PlanFeature(id={self.id}, feature='{self.feature_name}', included={self.is_included})>"


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    email = Column(String(100), unique=True, index=True, nullable=False)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    website = Column(String(200), nullable=True)

    # Información de suscripción
    subscription_plan_id = Column(
        Integer, ForeignKey("subscription_plans.id"), nullable=False
    )
    subscription_start_date = Column(DateTime(timezone=True), server_default=func.now())
    subscription_end_date = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    subscription_plan = relationship("SubscriptionPlan", back_populates="companies")
    users = relationship("User", back_populates="company", cascade="all, delete-orphan")
    company_products = relationship(
        "CompanyProduct", back_populates="company", cascade="all, delete-orphan"
    )
    company_customers = relationship(
        "CompanyCustomer", back_populates="company", cascade="all, delete-orphan"
    )
    sales = relationship("Sale", back_populates="company", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Company(id={self.id}, name='{self.name}', plan='{self.subscription_plan.name if self.subscription_plan else None}')>"

