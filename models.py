from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Enum,
    Float,
    UniqueConstraint,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base
import enum


# Enum para roles de usuario en la empresa
class UserRole(enum.Enum):
    OWNER = "owner"  # Dueño de la empresa
    ADMIN = "admin"  # Administrador
    EMPLOYEE = "employee"  # Empleado


# Enum para tipos de planes de suscripción
class PlanType(enum.Enum):
    FREE = "FREE"
    ESENCIAL = "ESENCIAL"
    PRO = "PRO"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    hashed_password = Column(String(255), nullable=False)  # Contraseña hasheada
    is_active = Column(Boolean, default=True, nullable=False)

    # Relación con la empresa
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.EMPLOYEE, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    company = relationship("Company", back_populates="users")

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}', role='{self.role.value}')>"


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

    def __repr__(self):
        return f"<Company(id={self.id}, name='{self.name}', plan='{self.subscription_plan.name if self.subscription_plan else None}')>"


class Product(Base):
    """Catálogo maestro de productos - Información base compartida"""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True, index=True)  # Categoría del producto
    unit = Column(
        String(50), default="unidad", nullable=False
    )  # unidad, kg, litros, etc.
    barcode = Column(String(100), nullable=True, unique=True, index=True)
    image_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Usuario que creó el producto en el catálogo maestro
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    creator = relationship("User", foreign_keys=[created_by])
    company_products = relationship(
        "CompanyProduct", back_populates="product", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (
            f"<Product(id={self.id}, name='{self.name}', category='{self.category}')>"
        )


class CompanyProduct(Base):
    """Productos específicos por empresa - Información particular de cada empresa"""

    __tablename__ = "company_products"

    id = Column(Integer, primary_key=True, index=True)

    # Relaciones
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    # Información específica de la empresa
    sku = Column(String(100), nullable=True, index=True)  # SKU interno de la empresa
    price = Column(Float, nullable=False, default=0.0)  # Precio de venta
    cost = Column(Float, nullable=True)  # Costo de adquisición
    stock = Column(Integer, default=0, nullable=False)  # Inventario actual
    min_stock = Column(Integer, default=0, nullable=True)  # Stock mínimo
    max_stock = Column(Integer, nullable=True)  # Stock máximo
    location = Column(String(100), nullable=True)  # Ubicación en almacén
    notes = Column(Text, nullable=True)  # Notas específicas
    is_active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    product = relationship("Product", back_populates="company_products")
    company = relationship("Company", back_populates="company_products")

    # Restricción: Una empresa no puede tener el mismo producto duplicado
    __table_args__ = (
        UniqueConstraint("product_id", "company_id", name="uq_product_company"),
    )

    def __repr__(self):
        return f"<CompanyProduct(id={self.id}, product_id={self.product_id}, company_id={self.company_id}, price={self.price})>"
