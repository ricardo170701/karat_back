"""
CRUD - Operaciones de base de datos (Create, Read, Update, Delete)
"""

from . import crud_base
from . import crud_companies
from . import crud_customers
from . import crud_products
from . import crud_reports
from . import crud_sales

__all__ = [
    "crud_base",
    "crud_companies",
    "crud_customers",
    "crud_products",
    "crud_reports",
    "crud_sales",
]
