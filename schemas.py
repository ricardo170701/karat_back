from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from models import UserRole, PlanType

# ========== ESQUEMAS DE AUTENTICACIÓN ==========


class UserLogin(BaseModel):
    """Esquema para login de usuario"""

    username: str
    password: str


class Token(BaseModel):
    """Esquema para respuesta de token JWT"""

    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Esquema para datos decodificados del token"""

    username: Optional[str] = None


class UserRegister(BaseModel):
    """Esquema para registro de nuevo usuario"""

    username: str
    email: EmailStr
    nombre: str
    apellido: str
    password: str


# ========== ESQUEMAS DE USUARIO ==========


class UserBase(BaseModel):
    username: str
    email: EmailStr
    nombre: str
    apellido: str
    is_active: bool = True


class UserCreate(UserBase):
    password: str  # Contraseña en texto plano
    company_id: Optional[int] = None
    role: UserRole = UserRole.EMPLOYEE


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    is_active: Optional[bool] = None
    company_id: Optional[int] = None
    role: Optional[UserRole] = None


class UserResponse(UserBase):
    id: int
    company_id: Optional[int] = None
    role: UserRole
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== ESQUEMAS DE PLANES DE SUSCRIPCIÓN ==========


class PlanFeatureBase(BaseModel):
    feature_name: str
    feature_description: Optional[str] = None
    is_included: bool = True
    limit_value: Optional[int] = None


class PlanFeatureCreate(PlanFeatureBase):
    pass


class PlanFeatureResponse(PlanFeatureBase):
    id: int
    plan_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SubscriptionPlanBase(BaseModel):
    name: str
    plan_type: PlanType
    description: Optional[str] = None
    price: float = 0.0
    max_users: Optional[int] = None
    max_projects: Optional[int] = None
    storage_gb: Optional[int] = None
    is_active: bool = True


class SubscriptionPlanCreate(SubscriptionPlanBase):
    features: List[PlanFeatureCreate] = []


class SubscriptionPlanUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    max_users: Optional[int] = None
    max_projects: Optional[int] = None
    storage_gb: Optional[int] = None
    is_active: Optional[bool] = None


class SubscriptionPlanResponse(SubscriptionPlanBase):
    id: int
    features: List[PlanFeatureResponse] = []
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== ESQUEMAS DE EMPRESA ==========


class CompanyBase(BaseModel):
    name: str
    description: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None


class CompanyCreate(CompanyBase):
    subscription_plan_id: int


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None
    subscription_plan_id: Optional[int] = None
    is_active: Optional[bool] = None


class CompanyResponse(CompanyBase):
    id: int
    subscription_plan_id: int
    subscription_start_date: datetime
    subscription_end_date: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CompanyWithPlanResponse(CompanyResponse):
    subscription_plan: SubscriptionPlanResponse
    users: List[UserResponse] = []

    class Config:
        from_attributes = True


# ========== ESQUEMAS DE PRODUCTOS ==========


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    unit: str = "unidad"
    barcode: Optional[str] = None
    image_url: Optional[str] = None
    is_active: bool = True


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    unit: Optional[str] = None
    barcode: Optional[str] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: int
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== ESQUEMAS DE PRODUCTOS POR EMPRESA ==========


class CompanyProductBase(BaseModel):
    sku: Optional[str] = None
    price: float = 0.0
    cost: Optional[float] = None
    stock: int = 0
    min_stock: Optional[int] = 0
    max_stock: Optional[int] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool = True


class CompanyProductCreate(CompanyProductBase):
    product_id: int


class CompanyProductUpdate(BaseModel):
    sku: Optional[str] = None
    price: Optional[float] = None
    cost: Optional[float] = None
    stock: Optional[int] = None
    min_stock: Optional[int] = None
    max_stock: Optional[int] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class CompanyProductResponse(CompanyProductBase):
    id: int
    product_id: int
    company_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CompanyProductWithDetails(CompanyProductResponse):
    """Respuesta con los detalles del producto base"""

    product: ProductResponse

    class Config:
        from_attributes = True


class ProductWithCompanies(ProductResponse):
    """Respuesta con las empresas que usan este producto"""

    company_products: List[CompanyProductResponse] = []

    class Config:
        from_attributes = True
