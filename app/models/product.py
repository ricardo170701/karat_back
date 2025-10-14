"""
Modelos de Productos
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .base import Base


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

