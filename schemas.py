from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from models import UserRole, PlanType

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
