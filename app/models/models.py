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
from app.core.database import Base
import enum


# Enum para roles de usuario en la empresa
class UserRole(enum.Enum):
    SUPERUSER = "SUPERUSER"  # Super usuario - acceso total a todas las empresas
    OWNER = "OWNER"  # Dueño de la empresa
    ADMIN = "ADMIN"  # Administrador
    EMPLOYEE = "EMPLOYEE"  # Empleado


# Enum para tipos de planes de suscripción
class PlanType(enum.Enum):
    FREE = "FREE"
    ESENCIAL = "ESENCIAL"
    PRO = "PRO"


# Enum para estados de venta
class SaleStatus(enum.Enum):
    PENDIENTE = "pendiente"  # Carrito abierto - se pueden agregar/quitar productos
    COMPLETADA = "completada"  # Venta cerrada - no se puede modificar
    CANCELADA = "cancelada"  # Venta cancelada
    REEMBOLSADA = "reembolsada"  # Venta reembolsada


# Enum para métodos de pago
class PaymentMethod(enum.Enum):
    EFECTIVO = "efectivo"
    TARJETA_DEBITO = "tarjeta_debito"
    TARJETA_CREDITO = "tarjeta_credito"
    TRANSFERENCIA = "transferencia"
    OTRO = "otro"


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
    company_customers = relationship(
        "CompanyCustomer", back_populates="company", cascade="all, delete-orphan"
    )
    sales = relationship("Sale", back_populates="company", cascade="all, delete-orphan")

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


class Country(Base):
    """Catálogo de países y sus códigos"""

    __tablename__ = "countries"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(
        String(2), unique=True, nullable=False, index=True
    )  # ISO 3166-1 alpha-2
    name = Column(String(100), nullable=False)  # Nombre del país
    phone_code = Column(String(10), nullable=True)  # Código telefónico (+58, +57, etc.)
    is_active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    document_types = relationship(
        "DocumentType", back_populates="country", cascade="all, delete-orphan"
    )
    customers = relationship("Customer", back_populates="country")

    def __repr__(self):
        return f"<Country(code='{self.code}', name='{self.name}')>"


class DocumentType(Base):
    """Tipos de documento por país"""

    __tablename__ = "document_types"

    id = Column(Integer, primary_key=True, index=True)
    country_code = Column(String(2), ForeignKey("countries.code"), nullable=False)
    code = Column(String(10), nullable=False, index=True)  # V, E, J, DNI, RUT, etc.
    name = Column(String(100), nullable=False)  # Nombre descriptivo
    description = Column(Text, nullable=True)
    format_example = Column(String(50), nullable=True)  # Ejemplo: 12345678
    is_active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    country = relationship("Country", back_populates="document_types")

    # Restricción: Un tipo de documento solo puede existir una vez por país
    __table_args__ = (
        UniqueConstraint("country_code", "code", name="uq_country_document_type"),
    )

    def __repr__(self):
        return f"<DocumentType(country='{self.country_code}', code='{self.code}', name='{self.name}')>"


class Customer(Base):
    """Catálogo maestro de clientes - Base de datos compartida entre todas las empresas"""

    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    email = Column(String(100), nullable=True, unique=True, index=True)
    phone = Column(String(20), nullable=True, index=True)

    # Sistema de identificación internacional
    country_code = Column(
        String(2), ForeignKey("countries.code"), nullable=True, index=True
    )  # FK a tabla countries
    document_type_code = Column(
        String(10), nullable=True, index=True
    )  # Código del tipo (validado contra document_types)
    document_number = Column(String(50), nullable=True, index=True)  # Solo el número

    # Campo legacy (mantener para compatibilidad - DEPRECATED)
    document_id = Column(
        String(50), nullable=True, index=True
    )  # DEPRECATED: Usar country_code + document_type + document_number

    address = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)  # Notas generales
    is_active = Column(Boolean, default=True, nullable=False)

    # Usuario que creó el cliente en el catálogo maestro
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    creator = relationship("User", foreign_keys=[created_by])
    country = relationship("Country", back_populates="customers")
    company_customers = relationship(
        "CompanyCustomer", back_populates="customer", cascade="all, delete-orphan"
    )

    # Restricción única: Un documento solo puede registrarse una vez por país
    __table_args__ = (
        UniqueConstraint(
            "country_code",
            "document_type_code",
            "document_number",
            name="uq_customer_international_document",
        ),
    )

    def __repr__(self):
        doc = (
            f"{self.country_code}-{self.document_type_code}-{self.document_number}"
            if all([self.country_code, self.document_type_code, self.document_number])
            else self.phone
        )
        return f"<Customer(id={self.id}, name='{self.name}', doc='{doc}')>"


class CompanyCustomer(Base):
    """Clientes específicos por empresa - Información y estadísticas por empresa"""

    __tablename__ = "company_customers"

    id = Column(Integer, primary_key=True, index=True)

    # Relaciones
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    # Información específica de la empresa
    internal_code = Column(
        String(50), nullable=True, index=True
    )  # Código interno del cliente
    notes = Column(Text, nullable=True)  # Notas privadas de la empresa
    credit_limit = Column(Float, default=0.0, nullable=True)  # Límite de crédito
    discount_percentage = Column(
        Float, default=0.0, nullable=True
    )  # Descuento especial
    is_vip = Column(Boolean, default=False, nullable=False)  # Cliente VIP
    is_active = Column(Boolean, default=True, nullable=False)  # Activo en esta empresa
    blocked = Column(Boolean, default=False, nullable=False)  # Bloqueado
    blocked_reason = Column(Text, nullable=True)

    # Estadísticas (se actualizan automáticamente con las ventas)
    first_purchase_date = Column(DateTime(timezone=True), nullable=True)
    last_purchase_date = Column(DateTime(timezone=True), nullable=True)
    total_purchases = Column(Integer, default=0, nullable=False)  # Cantidad de compras
    total_spent = Column(Float, default=0.0, nullable=False)  # Total gastado

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    customer = relationship("Customer", back_populates="company_customers")
    company = relationship("Company", back_populates="company_customers")

    # Restricción: Un cliente solo puede tener UN registro por empresa
    __table_args__ = (
        UniqueConstraint("customer_id", "company_id", name="uq_customer_company"),
    )

    def __repr__(self):
        return f"<CompanyCustomer(id={self.id}, customer_id={self.customer_id}, company_id={self.company_id}, total_spent={self.total_spent})>"


class Sale(Base):
    """Transacciones/Ventas - Core del sistema"""

    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)

    # Relaciones principales
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=True
    )  # Puede ser null para ventas sin cliente
    cashier_id = Column(
        Integer, ForeignKey("users.id"), nullable=False
    )  # Usuario que registra la venta

    # Información de la venta
    sale_number = Column(
        String(50), nullable=True, index=True
    )  # Número de ticket/factura
    sale_date = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Montos
    subtotal = Column(Float, default=0.0, nullable=False)
    tax = Column(Float, default=0.0, nullable=False)  # Impuestos (IVA, etc.)
    discount = Column(Float, default=0.0, nullable=False)  # Descuento total
    total = Column(Float, default=0.0, nullable=False)  # Total final

    # Método de pago y estado
    payment_method = Column(
        Enum(PaymentMethod), default=PaymentMethod.EFECTIVO, nullable=False
    )
    status = Column(Enum(SaleStatus), default=SaleStatus.PENDIENTE, nullable=False)

    # Información adicional
    notes = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(
        DateTime(timezone=True), nullable=True
    )  # Cuando se completa la venta

    # Relaciones
    company = relationship("Company", back_populates="sales")
    customer = relationship("Customer")
    cashier = relationship("User")
    items = relationship(
        "SaleItem", back_populates="sale", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Sale(id={self.id}, company_id={self.company_id}, total={self.total}, status='{self.status.value}')>"


class SaleItem(Base):
    """Detalle de items en las ventas"""

    __tablename__ = "sale_items"

    id = Column(Integer, primary_key=True, index=True)

    # Relaciones
    sale_id = Column(Integer, ForeignKey("sales.id"), nullable=False)
    company_product_id = Column(
        Integer, ForeignKey("company_products.id"), nullable=False
    )

    # Información del item
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(
        Float, nullable=False
    )  # Precio al momento de la venta (snapshot)
    discount = Column(Float, default=0.0, nullable=False)  # Descuento por item
    subtotal = Column(Float, nullable=False)  # (quantity * unit_price) - discount
    notes = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    sale = relationship("Sale", back_populates="items")
    company_product = relationship("CompanyProduct")

    def __repr__(self):
        return f"<SaleItem(id={self.id}, sale_id={self.sale_id}, quantity={self.quantity}, subtotal={self.subtotal})>"
