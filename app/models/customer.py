"""
Modelos de Clientes
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .base import Base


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

