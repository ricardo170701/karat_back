"""
Modelos de Ventas y Transacciones
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .base import Base, SaleStatus, PaymentMethod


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

