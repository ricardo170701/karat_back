from sqlalchemy.orm import Session
from app.models import Product, CompanyProduct
from app.schemas import (
    ProductCreate,
    ProductUpdate,
    CompanyProductCreate,
    CompanyProductUpdate,
)
from typing import List, Optional


# ========== OPERACIONES CRUD PARA PRODUCTOS BASE ==========


def get_product(db: Session, product_id: int) -> Optional[Product]:
    """Obtener un producto por su ID"""
    return db.query(Product).filter(Product.id == product_id).first()


def get_product_by_name(db: Session, name: str) -> Optional[Product]:
    """Obtener un producto por su nombre"""
    return db.query(Product).filter(Product.name == name).first()


def get_product_by_barcode(db: Session, barcode: str) -> Optional[Product]:
    """Obtener un producto por su código de barras"""
    return db.query(Product).filter(Product.barcode == barcode).first()


def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    search: Optional[str] = None,
) -> List[Product]:
    """Obtener lista de productos con filtros opcionales"""
    query = db.query(Product)

    if category:
        query = query.filter(Product.category == category)

    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    return query.offset(skip).limit(limit).all()


def create_product(
    db: Session, product: ProductCreate, created_by: Optional[int] = None
) -> Product:
    """Crear un nuevo producto en el catálogo maestro"""
    db_product = Product(
        name=product.name,
        description=product.description,
        category=product.category,
        unit=product.unit,
        barcode=product.barcode,
        image_url=product.image_url,
        is_active=product.is_active,
        created_by=created_by,
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def update_product(
    db: Session, product_id: int, product_update: ProductUpdate
) -> Optional[Product]:
    """Actualizar un producto existente"""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if db_product:
        update_data = product_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_product, field, value)
        db.commit()
        db.refresh(db_product)
    return db_product


def delete_product(db: Session, product_id: int) -> bool:
    """Eliminar un producto (eliminará en cascada los company_products)"""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return True
    return False


# ========== OPERACIONES CRUD PARA PRODUCTOS POR EMPRESA ==========


def get_company_product(
    db: Session, company_product_id: int
) -> Optional[CompanyProduct]:
    """Obtener un producto de empresa por su ID"""
    return (
        db.query(CompanyProduct).filter(CompanyProduct.id == company_product_id).first()
    )


def get_company_product_by_product_and_company(
    db: Session, product_id: int, company_id: int
) -> Optional[CompanyProduct]:
    """Verificar si una empresa ya tiene este producto"""
    return (
        db.query(CompanyProduct)
        .filter(
            CompanyProduct.product_id == product_id,
            CompanyProduct.company_id == company_id,
        )
        .first()
    )


def get_company_products(
    db: Session, company_id: int, skip: int = 0, limit: int = 100
) -> List[CompanyProduct]:
    """Obtener todos los productos de una empresa"""
    return (
        db.query(CompanyProduct)
        .filter(CompanyProduct.company_id == company_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_products_by_company(
    db: Session,
    company_id: int,
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    search: Optional[str] = None,
    only_active: bool = True,
) -> List[CompanyProduct]:
    """Obtener productos de una empresa con filtros"""
    query = (
        db.query(CompanyProduct)
        .join(Product)
        .filter(CompanyProduct.company_id == company_id)
    )

    if only_active:
        query = query.filter(CompanyProduct.is_active == True)

    if category:
        query = query.filter(Product.category == category)

    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    return query.offset(skip).limit(limit).all()


def create_company_product(
    db: Session, company_id: int, company_product: CompanyProductCreate
) -> CompanyProduct:
    """Agregar un producto a una empresa"""
    db_company_product = CompanyProduct(
        product_id=company_product.product_id,
        company_id=company_id,
        sku=company_product.sku,
        price=company_product.price,
        cost=company_product.cost,
        stock=company_product.stock,
        min_stock=company_product.min_stock,
        max_stock=company_product.max_stock,
        location=company_product.location,
        notes=company_product.notes,
        is_active=company_product.is_active,
    )
    db.add(db_company_product)
    db.commit()
    db.refresh(db_company_product)
    return db_company_product


def update_company_product(
    db: Session, company_product_id: int, company_product_update: CompanyProductUpdate
) -> Optional[CompanyProduct]:
    """Actualizar información específica de un producto en una empresa"""
    db_company_product = (
        db.query(CompanyProduct).filter(CompanyProduct.id == company_product_id).first()
    )
    if db_company_product:
        update_data = company_product_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_company_product, field, value)
        db.commit()
        db.refresh(db_company_product)
    return db_company_product


def update_company_product_stock(
    db: Session, company_product_id: int, quantity: int, operation: str = "add"
) -> Optional[CompanyProduct]:
    """Actualizar stock de un producto (add/subtract/set)"""
    db_company_product = (
        db.query(CompanyProduct).filter(CompanyProduct.id == company_product_id).first()
    )
    if db_company_product:
        if operation == "add":
            db_company_product.stock += quantity
        elif operation == "subtract":
            db_company_product.stock -= quantity
        elif operation == "set":
            db_company_product.stock = quantity

        # Asegurarse de que el stock no sea negativo
        if db_company_product.stock < 0:
            db_company_product.stock = 0

        db.commit()
        db.refresh(db_company_product)
    return db_company_product


def delete_company_product(db: Session, company_product_id: int) -> bool:
    """Eliminar un producto de una empresa"""
    db_company_product = (
        db.query(CompanyProduct).filter(CompanyProduct.id == company_product_id).first()
    )
    if db_company_product:
        db.delete(db_company_product)
        db.commit()
        return True
    return False


def get_low_stock_products(db: Session, company_id: int) -> List[CompanyProduct]:
    """Obtener productos con stock bajo (stock <= min_stock)"""
    return (
        db.query(CompanyProduct)
        .filter(
            CompanyProduct.company_id == company_id,
            CompanyProduct.is_active == True,
            CompanyProduct.stock <= CompanyProduct.min_stock,
        )
        .all()
    )
