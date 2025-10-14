from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Sale, SaleItem, SaleStatus, CompanyProduct, CompanyCustomer
from app.schemas import (
    SaleCreate,
    SaleUpdate,
    SaleItemCreate,
    SaleItemUpdate,
    AddItemToSale,
)
from typing import List, Optional
from datetime import datetime
from app.crud.crud_products import update_company_product_stock
from app.crud.crud_customers import update_customer_stats


# ========== OPERACIONES CRUD PARA VENTAS ==========


def get_sale(db: Session, sale_id: int) -> Optional[Sale]:
    """Obtener una venta por su ID"""
    return db.query(Sale).filter(Sale.id == sale_id).first()


def get_sales_by_company(
    db: Session,
    company_id: int,
    skip: int = 0,
    limit: int = 100,
    status: Optional[SaleStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> List[Sale]:
    """Obtener ventas de una empresa con filtros opcionales"""
    query = db.query(Sale).filter(Sale.company_id == company_id)

    if status:
        query = query.filter(Sale.status == status)

    if start_date:
        query = query.filter(Sale.sale_date >= start_date)

    if end_date:
        query = query.filter(Sale.sale_date <= end_date)

    return query.order_by(Sale.sale_date.desc()).offset(skip).limit(limit).all()


def get_pending_sales(db: Session, company_id: int) -> List[Sale]:
    """Obtener todas las ventas pendientes (carritos abiertos) de una empresa"""
    return (
        db.query(Sale)
        .filter(Sale.company_id == company_id, Sale.status == SaleStatus.PENDIENTE)
        .order_by(Sale.created_at.desc())
        .all()
    )


def get_sales_by_customer(
    db: Session, customer_id: int, skip: int = 0, limit: int = 100
) -> List[Sale]:
    """Obtener ventas de un cliente específico"""
    return (
        db.query(Sale)
        .filter(Sale.customer_id == customer_id)
        .order_by(Sale.sale_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_sales_by_cashier(
    db: Session, cashier_id: int, skip: int = 0, limit: int = 100
) -> List[Sale]:
    """Obtener ventas de un cajero/empleado específico"""
    return (
        db.query(Sale)
        .filter(Sale.cashier_id == cashier_id)
        .order_by(Sale.sale_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_sale(
    db: Session, company_id: int, cashier_id: int, sale: SaleCreate
) -> Sale:
    """
    Crear una nueva venta (carrito vacío)
    Por defecto se crea con estado PENDIENTE
    """
    db_sale = Sale(
        company_id=company_id,
        cashier_id=cashier_id,
        customer_id=sale.customer_id,
        sale_number=sale.sale_number,
        payment_method=sale.payment_method,
        notes=sale.notes,
        status=SaleStatus.PENDIENTE,  # Siempre inicia como pendiente
        subtotal=0.0,
        tax=0.0,
        discount=0.0,
        total=0.0,
    )
    db.add(db_sale)
    db.commit()
    db.refresh(db_sale)
    return db_sale


def update_sale(db: Session, sale_id: int, sale_update: SaleUpdate) -> Optional[Sale]:
    """
    Actualizar información general de una venta
    Solo se puede actualizar si está en estado PENDIENTE
    """
    db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not db_sale:
        return None

    # Validar que la venta esté pendiente
    if db_sale.status != SaleStatus.PENDIENTE:
        raise ValueError(
            f"No se puede modificar una venta con estado '{db_sale.status.value}'"
        )

    update_data = sale_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_sale, field, value)

    db.commit()
    db.refresh(db_sale)
    return db_sale


def delete_sale(db: Session, sale_id: int) -> bool:
    """
    Eliminar una venta
    Solo se puede eliminar si está en estado PENDIENTE
    """
    db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not db_sale:
        return False

    # Validar que la venta esté pendiente
    if db_sale.status != SaleStatus.PENDIENTE:
        raise ValueError(
            f"No se puede eliminar una venta con estado '{db_sale.status.value}'"
        )

    db.delete(db_sale)
    db.commit()
    return True


# ========== OPERACIONES CRUD PARA ITEMS DE VENTA ==========


def get_sale_item(db: Session, item_id: int) -> Optional[SaleItem]:
    """Obtener un item de venta por su ID"""
    return db.query(SaleItem).filter(SaleItem.id == item_id).first()


def get_sale_items(db: Session, sale_id: int) -> List[SaleItem]:
    """Obtener todos los items de una venta"""
    return db.query(SaleItem).filter(SaleItem.sale_id == sale_id).all()


def add_item_to_sale(
    db: Session, sale_id: int, item_data: AddItemToSale
) -> SaleItem:
    """
    Agregar un item al carrito (venta)
    Solo se puede agregar si la venta está PENDIENTE
    """
    # Verificar que la venta existe y está pendiente
    db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not db_sale:
        raise ValueError("Venta no encontrada")

    if db_sale.status != SaleStatus.PENDIENTE:
        raise ValueError(
            f"No se pueden agregar items a una venta con estado '{db_sale.status.value}'"
        )

    # Obtener el producto de la empresa
    db_product = (
        db.query(CompanyProduct)
        .filter(CompanyProduct.id == item_data.company_product_id)
        .first()
    )
    if not db_product:
        raise ValueError("Producto no encontrado")

    # Validar que el producto pertenece a la misma empresa de la venta
    if db_product.company_id != db_sale.company_id:
        raise ValueError("El producto no pertenece a la misma empresa de la venta")

    # Validar stock disponible
    if db_product.stock < item_data.quantity:
        raise ValueError(
            f"Stock insuficiente. Disponible: {db_product.stock}, Solicitado: {item_data.quantity}"
        )

    # Tomar el precio del producto (puede ser sobrescrito con descuento)
    unit_price = db_product.price

    # Calcular subtotal del item
    subtotal = (unit_price * item_data.quantity) - item_data.discount

    # Crear el item
    db_item = SaleItem(
        sale_id=sale_id,
        company_product_id=item_data.company_product_id,
        quantity=item_data.quantity,
        unit_price=unit_price,
        discount=item_data.discount,
        subtotal=subtotal,
        notes=item_data.notes,
    )

    db.add(db_item)
    db.commit()
    db.refresh(db_item)

    # Recalcular totales de la venta
    recalculate_sale_totals(db, sale_id)

    return db_item


def update_sale_item(
    db: Session, item_id: int, item_update: SaleItemUpdate
) -> Optional[SaleItem]:
    """
    Actualizar un item de venta
    Solo se puede actualizar si la venta está PENDIENTE
    """
    db_item = db.query(SaleItem).filter(SaleItem.id == item_id).first()
    if not db_item:
        return None

    # Verificar que la venta está pendiente
    db_sale = db.query(Sale).filter(Sale.id == db_item.sale_id).first()
    if db_sale.status != SaleStatus.PENDIENTE:
        raise ValueError(
            f"No se pueden modificar items de una venta con estado '{db_sale.status.value}'"
        )

    # Actualizar campos
    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)

    # Recalcular subtotal
    db_item.subtotal = (db_item.unit_price * db_item.quantity) - db_item.discount

    db.commit()
    db.refresh(db_item)

    # Recalcular totales de la venta
    recalculate_sale_totals(db, db_item.sale_id)

    return db_item


def delete_sale_item(db: Session, item_id: int) -> bool:
    """
    Eliminar un item de venta
    Solo se puede eliminar si la venta está PENDIENTE
    """
    db_item = db.query(SaleItem).filter(SaleItem.id == item_id).first()
    if not db_item:
        return False

    # Verificar que la venta está pendiente
    db_sale = db.query(Sale).filter(Sale.id == db_item.sale_id).first()
    if db_sale.status != SaleStatus.PENDIENTE:
        raise ValueError(
            f"No se pueden eliminar items de una venta con estado '{db_sale.status.value}'"
        )

    sale_id = db_item.sale_id
    db.delete(db_item)
    db.commit()

    # Recalcular totales de la venta
    recalculate_sale_totals(db, sale_id)

    return True


# ========== FUNCIONES DE NEGOCIO ==========


def recalculate_sale_totals(db: Session, sale_id: int) -> Sale:
    """Recalcular los totales de una venta basándose en sus items"""
    db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not db_sale:
        raise ValueError("Venta no encontrada")

    # Sumar subtotales de todos los items
    items_subtotal = (
        db.query(func.sum(SaleItem.subtotal))
        .filter(SaleItem.sale_id == sale_id)
        .scalar()
        or 0.0
    )

    # Actualizar subtotal
    db_sale.subtotal = items_subtotal

    # Calcular total: subtotal + impuestos - descuento
    db_sale.total = db_sale.subtotal + db_sale.tax - db_sale.discount

    db.commit()
    db.refresh(db_sale)
    return db_sale


def complete_sale(
    db: Session,
    sale_id: int,
    payment_method: Optional[str] = None,
    tax: Optional[float] = None,
    discount: Optional[float] = None,
    notes: Optional[str] = None,
) -> Sale:
    """
    Completar una venta (cerrar el carrito)
    - Cambia el estado a COMPLETADA
    - Actualiza el stock de productos
    - Actualiza estadísticas del cliente
    """
    db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not db_sale:
        raise ValueError("Venta no encontrada")

    # Validar que la venta esté pendiente
    if db_sale.status != SaleStatus.PENDIENTE:
        raise ValueError(
            f"Solo se pueden completar ventas con estado PENDIENTE. Estado actual: '{db_sale.status.value}'"
        )

    # Validar que la venta tenga items
    items = db.query(SaleItem).filter(SaleItem.sale_id == sale_id).all()
    if not items:
        raise ValueError("No se puede completar una venta sin items")

    # Actualizar información de la venta
    if payment_method:
        db_sale.payment_method = payment_method
    if tax is not None:
        db_sale.tax = tax
    if discount is not None:
        db_sale.discount = discount
    if notes:
        db_sale.notes = notes

    # Recalcular totales
    recalculate_sale_totals(db, sale_id)

    # Actualizar stock de productos
    for item in items:
        # Restar del stock
        update_company_product_stock(
            db,
            company_product_id=item.company_product_id,
            operation="subtract",
            quantity=item.quantity,
        )

    # Actualizar estadísticas del cliente (si hay cliente)
    if db_sale.customer_id:
        # Buscar la relación empresa-cliente
        company_customer = (
            db.query(CompanyCustomer)
            .filter(
                CompanyCustomer.customer_id == db_sale.customer_id,
                CompanyCustomer.company_id == db_sale.company_id,
            )
            .first()
        )

        if company_customer:
            update_customer_stats(
                db,
                company_customer_id=company_customer.id,
                sale_total=db_sale.total,
                sale_date=db_sale.sale_date,
            )

    # Cambiar estado a COMPLETADA
    db_sale.status = SaleStatus.COMPLETADA
    db_sale.completed_at = func.now()

    db.commit()
    db.refresh(db_sale)
    return db_sale


def cancel_sale(db: Session, sale_id: int, reason: Optional[str] = None) -> Sale:
    """
    Cancelar una venta
    Solo se puede cancelar si está PENDIENTE o COMPLETADA
    Si está COMPLETADA, se restaura el stock
    """
    db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not db_sale:
        raise ValueError("Venta no encontrada")

    # Si la venta estaba completada, restaurar stock
    if db_sale.status == SaleStatus.COMPLETADA:
        items = db.query(SaleItem).filter(SaleItem.sale_id == sale_id).all()
        for item in items:
            # Devolver al stock
            update_company_product_stock(
                db,
                company_product_id=item.company_product_id,
                operation="add",
                quantity=item.quantity,
            )

        # Revertir estadísticas del cliente (si hay)
        if db_sale.customer_id:
            company_customer = (
                db.query(CompanyCustomer)
                .filter(
                    CompanyCustomer.customer_id == db_sale.customer_id,
                    CompanyCustomer.company_id == db_sale.company_id,
                )
                .first()
            )
            if company_customer:
                company_customer.total_purchases -= 1
                company_customer.total_spent -= db_sale.total

    # Actualizar estado y notas
    db_sale.status = SaleStatus.CANCELADA
    if reason:
        db_sale.notes = f"{db_sale.notes or ''}\nMotivo de cancelación: {reason}"

    db.commit()
    db.refresh(db_sale)
    return db_sale


def refund_sale(db: Session, sale_id: int, reason: Optional[str] = None) -> Sale:
    """
    Reembolsar una venta
    Solo se puede reembolsar si está COMPLETADA
    Restaura el stock
    """
    db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not db_sale:
        raise ValueError("Venta no encontrada")

    # Validar que la venta esté completada
    if db_sale.status != SaleStatus.COMPLETADA:
        raise ValueError("Solo se pueden reembolsar ventas completadas")

    # Restaurar stock
    items = db.query(SaleItem).filter(SaleItem.sale_id == sale_id).all()
    for item in items:
        update_company_product_stock(
            db,
            company_product_id=item.company_product_id,
            operation="add",
            quantity=item.quantity,
        )

    # Revertir estadísticas del cliente
    if db_sale.customer_id:
        company_customer = (
            db.query(CompanyCustomer)
            .filter(
                CompanyCustomer.customer_id == db_sale.customer_id,
                CompanyCustomer.company_id == db_sale.company_id,
            )
            .first()
        )
        if company_customer:
            company_customer.total_purchases -= 1
            company_customer.total_spent -= db_sale.total

    # Actualizar estado
    db_sale.status = SaleStatus.REEMBOLSADA
    if reason:
        db_sale.notes = f"{db_sale.notes or ''}\nMotivo de reembolso: {reason}"

    db.commit()
    db.refresh(db_sale)
    return db_sale


# ========== FUNCIONES DE ESTADÍSTICAS ==========


def get_daily_sales_total(
    db: Session, company_id: int, date: Optional[datetime] = None
) -> float:
    """Obtener total de ventas de un día específico"""
    target_date = date or datetime.now()
    start_of_day = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = target_date.replace(hour=23, minute=59, second=59, microsecond=999999)

    total = (
        db.query(func.sum(Sale.total))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= start_of_day,
            Sale.sale_date <= end_of_day,
        )
        .scalar()
        or 0.0
    )

    return total


def get_sales_count(
    db: Session,
    company_id: int,
    status: Optional[SaleStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> int:
    """Contar ventas con filtros opcionales"""
    query = db.query(func.count(Sale.id)).filter(Sale.company_id == company_id)

    if status:
        query = query.filter(Sale.status == status)

    if start_date:
        query = query.filter(Sale.sale_date >= start_date)

    if end_date:
        query = query.filter(Sale.sale_date <= end_date)

    return query.scalar() or 0

