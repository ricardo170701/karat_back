from sqlalchemy.orm import Session
from app.models import Customer, CompanyCustomer, Country, DocumentType
from app.schemas import (
    CustomerCreate,
    CustomerUpdate,
    CompanyCustomerCreate,
    CompanyCustomerUpdate,
)
from typing import List, Optional


# ========== OPERACIONES CRUD PARA PAÍSES Y TIPOS DE DOCUMENTO ==========


def get_country(db: Session, country_code: str) -> Optional[Country]:
    """Obtener un país por su código ISO"""
    return db.query(Country).filter(Country.code == country_code).first()


def get_countries(db: Session, only_active: bool = True) -> List[Country]:
    """Obtener lista de países"""
    query = db.query(Country)
    if only_active:
        query = query.filter(Country.is_active == True)
    return query.order_by(Country.name).all()


def get_document_types_by_country(
    db: Session, country_code: str, only_active: bool = True
) -> List[DocumentType]:
    """Obtener tipos de documento de un país específico"""
    query = db.query(DocumentType).filter(DocumentType.country_code == country_code)
    if only_active:
        query = query.filter(DocumentType.is_active == True)
    return query.all()


def validate_document_type(
    db: Session, country_code: str, document_type_code: str
) -> bool:
    """Validar que un tipo de documento sea válido para un país"""
    doc_type = (
        db.query(DocumentType)
        .filter(
            DocumentType.country_code == country_code,
            DocumentType.code == document_type_code,
            DocumentType.is_active == True,
        )
        .first()
    )
    return doc_type is not None


# ========== OPERACIONES CRUD PARA CLIENTES BASE ==========


def get_customer(db: Session, customer_id: int) -> Optional[Customer]:
    """Obtener un cliente por su ID"""
    return db.query(Customer).filter(Customer.id == customer_id).first()


def get_customer_by_email(db: Session, email: str) -> Optional[Customer]:
    """Obtener un cliente por su email"""
    return db.query(Customer).filter(Customer.email == email).first()


def get_customer_by_phone(db: Session, phone: str) -> Optional[Customer]:
    """Obtener un cliente por su teléfono"""
    return db.query(Customer).filter(Customer.phone == phone).first()


def get_customer_by_document(db: Session, document_id: str) -> Optional[Customer]:
    """Obtener un cliente por su documento de identidad (campo legacy)"""
    return db.query(Customer).filter(Customer.document_id == document_id).first()


def get_customer_by_international_document(
    db: Session, country_code: str, document_type_code: str, document_number: str
) -> Optional[Customer]:
    """Obtener un cliente por su documento internacional (country + type + number)"""
    return (
        db.query(Customer)
        .filter(
            Customer.country_code == country_code,
            Customer.document_type_code == document_type_code,
            Customer.document_number == document_number,
        )
        .first()
    )


def get_customers(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    only_active: bool = True,
) -> List[Customer]:
    """Obtener lista de clientes con filtros opcionales"""
    query = db.query(Customer)

    if only_active:
        query = query.filter(Customer.is_active == True)

    if search:
        # Buscar en nombre, email o teléfono
        search_filter = f"%{search}%"
        query = query.filter(
            (Customer.name.ilike(search_filter))
            | (Customer.email.ilike(search_filter))
            | (Customer.phone.ilike(search_filter))
        )

    return query.offset(skip).limit(limit).all()


def create_customer(
    db: Session, customer: CustomerCreate, created_by: Optional[int] = None
) -> Customer:
    """Crear un nuevo cliente en el catálogo maestro"""
    db_customer = Customer(
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        # Sistema internacional
        country_code=customer.country_code,
        document_type_code=customer.document_type_code,
        document_number=customer.document_number,
        # Legacy
        document_id=customer.document_id,
        address=customer.address,
        notes=customer.notes,
        is_active=customer.is_active,
        created_by=created_by,
    )
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


def update_customer(
    db: Session, customer_id: int, customer_update: CustomerUpdate
) -> Optional[Customer]:
    """Actualizar un cliente existente"""
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if db_customer:
        update_data = customer_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_customer, field, value)
        db.commit()
        db.refresh(db_customer)
    return db_customer


def delete_customer(db: Session, customer_id: int) -> bool:
    """Eliminar un cliente (eliminará en cascada los company_customers)"""
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if db_customer:
        db.delete(db_customer)
        db.commit()
        return True
    return False


# ========== OPERACIONES CRUD PARA CLIENTES POR EMPRESA ==========


def get_company_customer(
    db: Session, company_customer_id: int
) -> Optional[CompanyCustomer]:
    """Obtener un cliente de empresa por su ID"""
    return (
        db.query(CompanyCustomer)
        .filter(CompanyCustomer.id == company_customer_id)
        .first()
    )


def get_company_customer_by_customer_and_company(
    db: Session, customer_id: int, company_id: int
) -> Optional[CompanyCustomer]:
    """Verificar si una empresa ya tiene este cliente"""
    return (
        db.query(CompanyCustomer)
        .filter(
            CompanyCustomer.customer_id == customer_id,
            CompanyCustomer.company_id == company_id,
        )
        .first()
    )


def get_company_customers(
    db: Session, company_id: int, skip: int = 0, limit: int = 100
) -> List[CompanyCustomer]:
    """Obtener todos los clientes de una empresa"""
    return (
        db.query(CompanyCustomer)
        .filter(CompanyCustomer.company_id == company_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_customers_by_company(
    db: Session,
    company_id: int,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    only_active: bool = True,
    only_vip: bool = False,
) -> List[CompanyCustomer]:
    """Obtener clientes de una empresa con filtros"""
    query = (
        db.query(CompanyCustomer)
        .join(Customer)
        .filter(CompanyCustomer.company_id == company_id)
    )

    if only_active:
        query = query.filter(CompanyCustomer.is_active == True)

    if only_vip:
        query = query.filter(CompanyCustomer.is_vip == True)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Customer.name.ilike(search_filter))
            | (Customer.email.ilike(search_filter))
            | (Customer.phone.ilike(search_filter))
        )

    return query.offset(skip).limit(limit).all()


def create_company_customer(
    db: Session, company_id: int, company_customer: CompanyCustomerCreate
) -> CompanyCustomer:
    """Agregar un cliente a una empresa"""
    db_company_customer = CompanyCustomer(
        customer_id=company_customer.customer_id,
        company_id=company_id,
        internal_code=company_customer.internal_code,
        notes=company_customer.notes,
        credit_limit=company_customer.credit_limit,
        discount_percentage=company_customer.discount_percentage,
        is_vip=company_customer.is_vip,
        is_active=company_customer.is_active,
        blocked=company_customer.blocked,
        blocked_reason=company_customer.blocked_reason,
    )
    db.add(db_company_customer)
    db.commit()
    db.refresh(db_company_customer)
    return db_company_customer


def update_company_customer(
    db: Session,
    company_customer_id: int,
    company_customer_update: CompanyCustomerUpdate,
) -> Optional[CompanyCustomer]:
    """Actualizar información específica de un cliente en una empresa"""
    db_company_customer = (
        db.query(CompanyCustomer)
        .filter(CompanyCustomer.id == company_customer_id)
        .first()
    )
    if db_company_customer:
        update_data = company_customer_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_company_customer, field, value)
        db.commit()
        db.refresh(db_company_customer)
    return db_company_customer


def delete_company_customer(db: Session, company_customer_id: int) -> bool:
    """Eliminar un cliente de una empresa (desasociar)"""
    db_company_customer = (
        db.query(CompanyCustomer)
        .filter(CompanyCustomer.id == company_customer_id)
        .first()
    )
    if db_company_customer:
        db.delete(db_company_customer)
        db.commit()
        return True
    return False


def get_vip_customers(db: Session, company_id: int) -> List[CompanyCustomer]:
    """Obtener clientes VIP de una empresa"""
    return (
        db.query(CompanyCustomer)
        .filter(
            CompanyCustomer.company_id == company_id,
            CompanyCustomer.is_vip == True,
            CompanyCustomer.is_active == True,
        )
        .all()
    )


def get_top_customers(
    db: Session, company_id: int, limit: int = 10
) -> List[CompanyCustomer]:
    """Obtener los mejores clientes por total gastado"""
    return (
        db.query(CompanyCustomer)
        .filter(
            CompanyCustomer.company_id == company_id, CompanyCustomer.is_active == True
        )
        .order_by(CompanyCustomer.total_spent.desc())
        .limit(limit)
        .all()
    )


def get_blocked_customers(db: Session, company_id: int) -> List[CompanyCustomer]:
    """Obtener clientes bloqueados de una empresa"""
    return (
        db.query(CompanyCustomer)
        .filter(
            CompanyCustomer.company_id == company_id, CompanyCustomer.blocked == True
        )
        .all()
    )


def update_customer_stats(
    db: Session,
    company_customer_id: int,
    sale_total: float,
    sale_date: Optional[str] = None,
) -> Optional[CompanyCustomer]:
    """
    Actualizar estadísticas de cliente después de una venta
    (Se llamará automáticamente desde el sistema de ventas)
    """
    db_company_customer = (
        db.query(CompanyCustomer)
        .filter(CompanyCustomer.id == company_customer_id)
        .first()
    )
    if db_company_customer:
        # Actualizar primera compra si es la primera
        if db_company_customer.first_purchase_date is None and sale_date:
            db_company_customer.first_purchase_date = sale_date

        # Actualizar última compra
        if sale_date:
            db_company_customer.last_purchase_date = sale_date

        # Incrementar totales
        db_company_customer.total_purchases += 1
        db_company_customer.total_spent += sale_total

        db.commit()
        db.refresh(db_company_customer)
    return db_company_customer
