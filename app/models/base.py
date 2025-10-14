"""
Base y enums compartidos
"""

import enum
from app.core.database import Base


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

