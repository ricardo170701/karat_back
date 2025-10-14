from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from app.models import (
    Sale,
    SaleItem,
    CompanyProduct,
    Product,
    CompanyCustomer,
    Customer,
    SaleStatus,
)
from typing import Dict, List, Optional
from datetime import datetime, date, timedelta


# ========== REPORTES DIARIOS ==========


def get_daily_sales_report(
    db: Session, company_id: int, report_date: Optional[date] = None
) -> Dict:
    """
    Reporte de ventas del día (reemplaza la suma manual del cuaderno)
    """
    if report_date is None:
        report_date = date.today()

    # Definir el rango del día
    start_datetime = datetime.combine(report_date, datetime.min.time())
    end_datetime = datetime.combine(report_date, datetime.max.time())

    # Total de ventas completadas del día
    sales_query = db.query(Sale).filter(
        Sale.company_id == company_id,
        Sale.status == SaleStatus.COMPLETADA,
        Sale.sale_date >= start_datetime,
        Sale.sale_date <= end_datetime,
    )

    total_sales = sales_query.count()
    total_amount = sales_query.with_entities(func.sum(Sale.total)).scalar() or 0.0
    total_discount = sales_query.with_entities(func.sum(Sale.discount)).scalar() or 0.0
    total_tax = sales_query.with_entities(func.sum(Sale.tax)).scalar() or 0.0

    # Ventas por método de pago
    payment_methods = (
        db.query(
            Sale.payment_method,
            func.count(Sale.id).label("count"),
            func.sum(Sale.total).label("total"),
        )
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= start_datetime,
            Sale.sale_date <= end_datetime,
        )
        .group_by(Sale.payment_method)
        .all()
    )

    # Ticket promedio
    average_ticket = total_amount / total_sales if total_sales > 0 else 0.0

    # Clientes atendidos (únicos)
    customers_served = (
        db.query(func.count(func.distinct(Sale.customer_id)))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.customer_id.isnot(None),
            Sale.sale_date >= start_datetime,
            Sale.sale_date <= end_datetime,
        )
        .scalar()
        or 0
    )

    return {
        "date": report_date.isoformat(),
        "total_sales": total_sales,
        "total_amount": float(total_amount),
        "total_discount": float(total_discount),
        "total_tax": float(total_tax),
        "average_ticket": float(average_ticket),
        "customers_served": customers_served,
        "payment_methods": [
            {
                "method": pm[0] or "No especificado",
                "count": pm[1],
                "total": float(pm[2] or 0.0),
            }
            for pm in payment_methods
        ],
    }


# ========== REPORTES POR PERÍODO ==========


def get_sales_by_period(
    db: Session, company_id: int, start_date: datetime, end_date: datetime
) -> Dict:
    """Reporte de ventas por rango de fechas"""

    sales_query = db.query(Sale).filter(
        Sale.company_id == company_id,
        Sale.status == SaleStatus.COMPLETADA,
        Sale.sale_date >= start_date,
        Sale.sale_date <= end_date,
    )

    total_sales = sales_query.count()
    total_amount = sales_query.with_entities(func.sum(Sale.total)).scalar() or 0.0
    total_discount = sales_query.with_entities(func.sum(Sale.discount)).scalar() or 0.0

    # Ventas por día
    daily_sales = (
        db.query(
            func.date(Sale.sale_date).label("date"),
            func.count(Sale.id).label("count"),
            func.sum(Sale.total).label("total"),
        )
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= start_date,
            Sale.sale_date <= end_date,
        )
        .group_by(func.date(Sale.sale_date))
        .order_by(func.date(Sale.sale_date))
        .all()
    )

    average_ticket = total_amount / total_sales if total_sales > 0 else 0.0

    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "total_sales": total_sales,
        "total_amount": float(total_amount),
        "total_discount": float(total_discount),
        "average_ticket": float(average_ticket),
        "daily_breakdown": [
            {
                "date": day[0].isoformat(),
                "sales_count": day[1],
                "total_amount": float(day[2] or 0.0),
            }
            for day in daily_sales
        ],
    }


# ========== REPORTES DE PRODUCTOS ==========


def get_products_report(
    db: Session,
    company_id: int,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 50,
) -> Dict:
    """Reporte de productos más vendidos y estadísticas de inventario"""

    # Productos más vendidos
    query = (
        db.query(
            Product.id,
            Product.name,
            Product.category,
            func.sum(SaleItem.quantity).label("total_quantity"),
            func.sum(SaleItem.subtotal).label("total_revenue"),
            func.count(func.distinct(SaleItem.sale_id)).label("times_sold"),
        )
        .join(CompanyProduct, CompanyProduct.product_id == Product.id)
        .join(SaleItem, SaleItem.company_product_id == CompanyProduct.id)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .filter(Sale.company_id == company_id, Sale.status == SaleStatus.COMPLETADA)
    )

    if start_date:
        query = query.filter(Sale.sale_date >= start_date)
    if end_date:
        query = query.filter(Sale.sale_date <= end_date)

    top_products = (
        query.group_by(Product.id, Product.name, Product.category)
        .order_by(func.sum(SaleItem.subtotal).desc())
        .limit(limit)
        .all()
    )

    # Valor total del inventario actual
    inventory_value = (
        db.query(func.sum(CompanyProduct.stock * CompanyProduct.price))
        .filter(
            CompanyProduct.company_id == company_id, CompanyProduct.is_active == True
        )
        .scalar()
        or 0.0
    )

    # Total de productos activos
    total_products = (
        db.query(func.count(CompanyProduct.id))
        .filter(
            CompanyProduct.company_id == company_id, CompanyProduct.is_active == True
        )
        .scalar()
        or 0
    )

    # Productos con stock bajo
    low_stock_count = (
        db.query(func.count(CompanyProduct.id))
        .filter(
            CompanyProduct.company_id == company_id,
            CompanyProduct.is_active == True,
            CompanyProduct.stock <= CompanyProduct.min_stock,
        )
        .scalar()
        or 0
    )

    return {
        "total_products": total_products,
        "inventory_value": float(inventory_value),
        "low_stock_count": low_stock_count,
        "top_products": [
            {
                "product_id": p[0],
                "product_name": p[1],
                "category": p[2],
                "quantity_sold": int(p[3]),
                "revenue": float(p[4] or 0.0),
                "times_sold": int(p[5]),
            }
            for p in top_products
        ],
    }


# ========== REPORTES DE CLIENTES ==========


def get_customers_report(
    db: Session,
    company_id: int,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 50,
) -> Dict:
    """Reporte de clientes: frecuentes, nuevos, con mayor gasto"""

    # Clientes con mayor gasto
    top_customers = (
        db.query(
            Customer.id,
            Customer.name,
            Customer.phone,
            CompanyCustomer.total_purchases,
            CompanyCustomer.total_spent,
            CompanyCustomer.is_vip,
            CompanyCustomer.last_purchase_date,
        )
        .join(CompanyCustomer, CompanyCustomer.customer_id == Customer.id)
        .filter(
            CompanyCustomer.company_id == company_id, CompanyCustomer.is_active == True
        )
        .order_by(CompanyCustomer.total_spent.desc())
        .limit(limit)
        .all()
    )

    # Total de clientes activos
    total_customers = (
        db.query(func.count(CompanyCustomer.id))
        .filter(
            CompanyCustomer.company_id == company_id, CompanyCustomer.is_active == True
        )
        .scalar()
        or 0
    )

    # Clientes VIP
    vip_count = (
        db.query(func.count(CompanyCustomer.id))
        .filter(
            CompanyCustomer.company_id == company_id,
            CompanyCustomer.is_vip == True,
            CompanyCustomer.is_active == True,
        )
        .scalar()
        or 0
    )

    # Clientes nuevos (primera compra en el período)
    new_customers = 0
    if start_date and end_date:
        new_customers = (
            db.query(func.count(CompanyCustomer.id))
            .filter(
                CompanyCustomer.company_id == company_id,
                CompanyCustomer.first_purchase_date >= start_date,
                CompanyCustomer.first_purchase_date <= end_date,
            )
            .scalar()
            or 0
        )

    # Clientes recurrentes (más de 1 compra)
    recurring_customers = (
        db.query(func.count(CompanyCustomer.id))
        .filter(
            CompanyCustomer.company_id == company_id,
            CompanyCustomer.total_purchases > 1,
            CompanyCustomer.is_active == True,
        )
        .scalar()
        or 0
    )

    return {
        "total_customers": total_customers,
        "vip_customers": vip_count,
        "new_customers": new_customers,
        "recurring_customers": recurring_customers,
        "top_customers": [
            {
                "customer_id": c[0],
                "customer_name": c[1],
                "phone": c[2],
                "total_purchases": c[3],
                "total_spent": float(c[4]),
                "is_vip": c[5],
                "last_purchase": c[6].isoformat() if c[6] else None,
            }
            for c in top_customers
        ],
    }


# ========== DASHBOARD GENERAL ==========


def get_dashboard_stats(
    db: Session,
    company_id: int,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> Dict:
    """
    Dashboard con métricas principales en tiempo real
    Reemplaza el resumen manual del día
    """

    # Si no se especifica rango, usar el día actual
    if not start_date:
        start_date = datetime.combine(date.today(), datetime.min.time())
    if not end_date:
        end_date = datetime.combine(date.today(), datetime.max.time())

    # Ventas del período
    sales_query = db.query(Sale).filter(
        Sale.company_id == company_id,
        Sale.status == SaleStatus.COMPLETADA,
        Sale.sale_date >= start_date,
        Sale.sale_date <= end_date,
    )

    # Métricas básicas
    total_sales = sales_query.count()
    total_revenue = sales_query.with_entities(func.sum(Sale.total)).scalar() or 0.0
    average_ticket = total_revenue / total_sales if total_sales > 0 else 0.0

    # Ventas pendientes (carritos abiertos)
    pending_sales = (
        db.query(func.count(Sale.id))
        .filter(Sale.company_id == company_id, Sale.status == SaleStatus.PENDING)
        .scalar()
        or 0
    )

    # Productos con stock bajo
    low_stock = (
        db.query(func.count(CompanyProduct.id))
        .filter(
            CompanyProduct.company_id == company_id,
            CompanyProduct.is_active == True,
            CompanyProduct.stock <= CompanyProduct.min_stock,
        )
        .scalar()
        or 0
    )

    # Clientes atendidos hoy
    customers_today = (
        db.query(func.count(func.distinct(Sale.customer_id)))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.customer_id.isnot(None),
            Sale.sale_date >= start_date,
            Sale.sale_date <= end_date,
        )
        .scalar()
        or 0
    )

    # Producto más vendido del período
    top_product = (
        db.query(Product.name, func.sum(SaleItem.quantity).label("total_quantity"))
        .join(CompanyProduct, CompanyProduct.product_id == Product.id)
        .join(SaleItem, SaleItem.company_product_id == CompanyProduct.id)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= start_date,
            Sale.sale_date <= end_date,
        )
        .group_by(Product.name)
        .order_by(func.sum(SaleItem.quantity).desc())
        .first()
    )

    # Comparación con período anterior (mismo día semana pasada o mes pasado)
    days_diff = (end_date - start_date).days + 1
    previous_start = start_date - timedelta(days=days_diff)
    previous_end = end_date - timedelta(days=days_diff)

    previous_sales = (
        db.query(func.count(Sale.id))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= previous_start,
            Sale.sale_date <= previous_end,
        )
        .scalar()
        or 0
    )

    previous_revenue = (
        db.query(func.sum(Sale.total))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= previous_start,
            Sale.sale_date <= previous_end,
        )
        .scalar()
        or 0.0
    )

    # Calcular variación
    sales_variation = 0.0
    revenue_variation = 0.0

    if previous_sales > 0:
        sales_variation = ((total_sales - previous_sales) / previous_sales) * 100

    if previous_revenue > 0:
        revenue_variation = (
            (total_revenue - previous_revenue) / previous_revenue
        ) * 100

    return {
        "period": {"start": start_date.isoformat(), "end": end_date.isoformat()},
        "sales": {
            "total": total_sales,
            "total_amount": float(total_revenue),
            "average_ticket": float(average_ticket),
            "total_discount": float(total_discount),
            "total_tax": float(total_tax),
        },
        "customers": {"served": customers_today, "pending_carts": pending_sales},
        "inventory": {"low_stock_alerts": low_stock},
        "top_product": {
            "name": top_product[0] if top_product else "N/A",
            "quantity_sold": int(top_product[1]) if top_product else 0,
        },
        "comparison": {
            "previous_period": {
                "start": previous_start.isoformat(),
                "end": previous_end.isoformat(),
                "sales": previous_sales,
                "revenue": float(previous_revenue),
            },
            "variation": {
                "sales_percent": float(sales_variation),
                "revenue_percent": float(revenue_variation),
            },
        },
    }


# ========== REPORTES DE VENTAS POR HORA ==========


def get_sales_by_hour(
    db: Session, company_id: int, report_date: Optional[date] = None
) -> List[Dict]:
    """Distribución de ventas por hora del día"""

    if report_date is None:
        report_date = date.today()

    start_datetime = datetime.combine(report_date, datetime.min.time())
    end_datetime = datetime.combine(report_date, datetime.max.time())

    hourly_sales = (
        db.query(
            extract("hour", Sale.sale_date).label("hour"),
            func.count(Sale.id).label("count"),
            func.sum(Sale.total).label("total"),
        )
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= start_datetime,
            Sale.sale_date <= end_datetime,
        )
        .group_by(extract("hour", Sale.sale_date))
        .order_by("hour")
        .all()
    )

    return [
        {"hour": int(h[0]), "sales_count": h[1], "total_amount": float(h[2] or 0.0)}
        for h in hourly_sales
    ]


# ========== REPORTE DE CATEGORÍAS ==========


def get_sales_by_category(
    db: Session,
    company_id: int,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> List[Dict]:
    """Ventas agrupadas por categoría de producto"""

    query = (
        db.query(
            Product.category,
            func.count(func.distinct(SaleItem.id)).label("items_sold"),
            func.sum(SaleItem.quantity).label("total_quantity"),
            func.sum(SaleItem.subtotal).label("total_revenue"),
        )
        .join(CompanyProduct, CompanyProduct.product_id == Product.id)
        .join(SaleItem, SaleItem.company_product_id == CompanyProduct.id)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .filter(Sale.company_id == company_id, Sale.status == SaleStatus.COMPLETADA)
    )

    if start_date:
        query = query.filter(Sale.sale_date >= start_date)
    if end_date:
        query = query.filter(Sale.sale_date <= end_date)

    category_sales = (
        query.group_by(Product.category)
        .order_by(func.sum(SaleItem.subtotal).desc())
        .all()
    )

    return [
        {
            "category": cat[0] or "Sin categoría",
            "items_sold": cat[1],
            "total_quantity": int(cat[2]),
            "total_revenue": float(cat[3] or 0.0),
        }
        for cat in category_sales
    ]


# ========== REPORTE DE INVENTARIO ==========


def get_inventory_report(db: Session, company_id: int) -> Dict:
    """Reporte completo de inventario"""

    # Productos activos
    active_products = (
        db.query(func.count(CompanyProduct.id))
        .filter(
            CompanyProduct.company_id == company_id, CompanyProduct.is_active == True
        )
        .scalar()
        or 0
    )

    # Valor total del inventario
    inventory_value = (
        db.query(func.sum(CompanyProduct.stock * CompanyProduct.cost))
        .filter(
            CompanyProduct.company_id == company_id, CompanyProduct.is_active == True
        )
        .scalar()
        or 0.0
    )

    # Valor potencial de venta
    sale_value = (
        db.query(func.sum(CompanyProduct.stock * CompanyProduct.price))
        .filter(
            CompanyProduct.company_id == company_id, CompanyProduct.is_active == True
        )
        .scalar()
        or 0.0
    )

    # Total de unidades en stock
    total_units = (
        db.query(func.sum(CompanyProduct.stock))
        .filter(
            CompanyProduct.company_id == company_id, CompanyProduct.is_active == True
        )
        .scalar()
        or 0
    )

    # Productos sin stock
    out_of_stock = (
        db.query(func.count(CompanyProduct.id))
        .filter(
            CompanyProduct.company_id == company_id,
            CompanyProduct.is_active == True,
            CompanyProduct.stock == 0,
        )
        .scalar()
        or 0
    )

    # Productos con stock bajo
    low_stock = (
        db.query(func.count(CompanyProduct.id))
        .filter(
            CompanyProduct.company_id == company_id,
            CompanyProduct.is_active == True,
            CompanyProduct.stock > 0,
            CompanyProduct.stock <= CompanyProduct.min_stock,
        )
        .scalar()
        or 0
    )

    return {
        "total_products": active_products,
        "total_units_in_stock": int(total_units),
        "inventory_cost_value": float(inventory_value),
        "inventory_sale_value": float(sale_value),
        "potential_profit": float(sale_value - inventory_value),
        "out_of_stock": out_of_stock,
        "low_stock_alerts": low_stock,
    }


# ========== COMPARATIVAS Y TENDENCIAS ==========


def get_monthly_comparison(db: Session, company_id: int, year: int, month: int) -> Dict:
    """Comparación del mes actual vs mes anterior"""

    # Mes actual
    current_start = datetime(year, month, 1)
    if month == 12:
        current_end = datetime(year + 1, 1, 1) - timedelta(seconds=1)
    else:
        current_end = datetime(year, month + 1, 1) - timedelta(seconds=1)

    # Mes anterior
    if month == 1:
        previous_start = datetime(year - 1, 12, 1)
        previous_end = datetime(year, 1, 1) - timedelta(seconds=1)
    else:
        previous_start = datetime(year, month - 1, 1)
        previous_end = datetime(year, month, 1) - timedelta(seconds=1)

    # Stats mes actual
    current_sales = (
        db.query(func.count(Sale.id))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= current_start,
            Sale.sale_date <= current_end,
        )
        .scalar()
        or 0
    )

    current_revenue = (
        db.query(func.sum(Sale.total))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= current_start,
            Sale.sale_date <= current_end,
        )
        .scalar()
        or 0.0
    )

    # Stats mes anterior
    previous_sales = (
        db.query(func.count(Sale.id))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= previous_start,
            Sale.sale_date <= previous_end,
        )
        .scalar()
        or 0
    )

    previous_revenue = (
        db.query(func.sum(Sale.total))
        .filter(
            Sale.company_id == company_id,
            Sale.status == SaleStatus.COMPLETADA,
            Sale.sale_date >= previous_start,
            Sale.sale_date <= previous_end,
        )
        .scalar()
        or 0.0
    )

    # Calcular variaciones
    sales_variation = 0.0
    revenue_variation = 0.0

    if previous_sales > 0:
        sales_variation = ((current_sales - previous_sales) / previous_sales) * 100
    if previous_revenue > 0:
        revenue_variation = (
            (current_revenue - previous_revenue) / previous_revenue
        ) * 100

    return {
        "current_month": {
            "year": year,
            "month": month,
            "sales": current_sales,
            "revenue": float(current_revenue),
        },
        "previous_month": {"sales": previous_sales, "revenue": float(previous_revenue)},
        "variation": {
            "sales_percent": float(sales_variation),
            "revenue_percent": float(revenue_variation),
            "trend": (
                "up"
                if sales_variation > 0
                else "down" if sales_variation < 0 else "stable"
            ),
        },
    }
