from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from app.models import UserRole, PlanType, SaleStatus, PaymentMethod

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


# ========== ESQUEMAS DE PAÍSES Y TIPOS DE DOCUMENTO ==========


class DocumentTypeBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    format_example: Optional[str] = None
    is_active: bool = True


class DocumentTypeResponse(DocumentTypeBase):
    id: int
    country_code: str
    created_at: datetime

    class Config:
        from_attributes = True


class CountryBase(BaseModel):
    code: str
    name: str
    phone_code: Optional[str] = None
    is_active: bool = True


class CountryCreate(CountryBase):
    pass


class CountryResponse(CountryBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CountryWithDocumentTypes(CountryResponse):
    """País con sus tipos de documento"""

    document_types: List[DocumentTypeResponse] = []

    class Config:
        from_attributes = True


# ========== ESQUEMAS DE CLIENTES ==========


class CustomerBase(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None

    # Sistema de identificación internacional
    country_code: Optional[str] = None  # VE, CO, AR, US, MX, etc.
    document_type_code: Optional[str] = None  # V, E, J, DNI, RUT, CC, etc.
    document_number: Optional[str] = None  # Solo el número

    # Campo legacy (deprecated)
    document_id: Optional[str] = None  # DEPRECATED

    address: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool = True


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None

    # Sistema de identificación internacional
    country_code: Optional[str] = None
    document_type_code: Optional[str] = None
    document_number: Optional[str] = None

    # Campo legacy (deprecated)
    document_id: Optional[str] = None

    address: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class CustomerResponse(CustomerBase):
    id: int
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== ESQUEMAS DE CLIENTES POR EMPRESA ==========


class CompanyCustomerBase(BaseModel):
    internal_code: Optional[str] = None
    notes: Optional[str] = None
    credit_limit: Optional[float] = 0.0
    discount_percentage: Optional[float] = 0.0
    is_vip: bool = False
    is_active: bool = True
    blocked: bool = False
    blocked_reason: Optional[str] = None


class CompanyCustomerCreate(CompanyCustomerBase):
    customer_id: int


class CompanyCustomerUpdate(BaseModel):
    internal_code: Optional[str] = None
    notes: Optional[str] = None
    credit_limit: Optional[float] = None
    discount_percentage: Optional[float] = None
    is_vip: Optional[bool] = None
    is_active: Optional[bool] = None
    blocked: Optional[bool] = None
    blocked_reason: Optional[str] = None


class CompanyCustomerResponse(CompanyCustomerBase):
    id: int
    customer_id: int
    company_id: int
    first_purchase_date: Optional[datetime] = None
    last_purchase_date: Optional[datetime] = None
    total_purchases: int
    total_spent: float
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CompanyCustomerWithDetails(CompanyCustomerResponse):
    """Respuesta con los detalles del cliente base"""

    customer: CustomerResponse

    class Config:
        from_attributes = True


class CustomerWithCompanies(CustomerResponse):
    """Respuesta con las empresas donde este cliente ha comprado"""

    company_customers: List[CompanyCustomerResponse] = []

    class Config:
        from_attributes = True


# ========== ESQUEMAS DE REPORTES ==========


class PaymentMethodSummary(BaseModel):
    """Resumen por método de pago"""

    method: str
    count: int
    total: float


class DailyReport(BaseModel):
    """Reporte diario de ventas"""

    date: str
    total_sales: int
    total_amount: float
    total_discount: float
    total_tax: float
    average_ticket: float
    customers_served: int
    payment_methods: List[PaymentMethodSummary]


class DailySalesBreakdown(BaseModel):
    """Desglose de ventas por día"""

    date: str
    sales_count: int
    total_amount: float


class PeriodReport(BaseModel):
    """Reporte de ventas por período"""

    start_date: str
    end_date: str
    total_sales: int
    total_amount: float
    total_discount: float
    average_ticket: float
    daily_breakdown: List[DailySalesBreakdown]


class TopProduct(BaseModel):
    """Producto más vendido"""

    product_id: int
    product_name: str
    category: Optional[str]
    quantity_sold: int
    revenue: float
    times_sold: int


class ProductsReport(BaseModel):
    """Reporte de productos"""

    total_products: int
    inventory_value: float
    low_stock_count: int
    top_products: List[TopProduct]


class TopCustomer(BaseModel):
    """Cliente top"""

    customer_id: int
    customer_name: str
    phone: Optional[str]
    total_purchases: int
    total_spent: float
    is_vip: bool
    last_purchase: Optional[str]


class CustomersReport(BaseModel):
    """Reporte de clientes"""

    total_customers: int
    vip_customers: int
    new_customers: int
    recurring_customers: int
    top_customers: List[TopCustomer]


class SalesPeriodSummary(BaseModel):
    """Resumen de ventas de un período"""

    total: int
    revenue: float


class VariationStats(BaseModel):
    """Estadísticas de variación"""

    sales_percent: float
    revenue_percent: float
    trend: str  # up, down, stable


class ComparisonData(BaseModel):
    """Datos de comparación entre períodos"""

    previous_period: SalesPeriodSummary
    variation: VariationStats


class SalesMetrics(BaseModel):
    """Métricas de ventas"""

    total: int
    total_amount: float
    average_ticket: float
    total_discount: float
    total_tax: float


class CustomersMetrics(BaseModel):
    """Métricas de clientes"""

    served: int
    pending_carts: int


class InventoryMetrics(BaseModel):
    """Métricas de inventario"""

    low_stock_alerts: int


class TopProductSimple(BaseModel):
    """Producto top simplificado"""

    name: str
    quantity_sold: int


class PeriodInfo(BaseModel):
    """Información del período"""

    start: str
    end: str


class DashboardStats(BaseModel):
    """Dashboard principal con todas las métricas"""

    period: PeriodInfo
    sales: SalesMetrics
    customers: CustomersMetrics
    inventory: InventoryMetrics
    top_product: TopProductSimple
    comparison: ComparisonData


class HourlySales(BaseModel):
    """Ventas por hora"""

    hour: int
    sales_count: int
    total_amount: float


class CategorySales(BaseModel):
    """Ventas por categoría"""

    category: str
    items_sold: int
    total_quantity: int
    total_revenue: float


class InventoryReport(BaseModel):
    """Reporte completo de inventario"""

    total_products: int
    total_units_in_stock: int
    inventory_cost_value: float
    inventory_sale_value: float
    potential_profit: float
    out_of_stock: int
    low_stock_alerts: int


class MonthSummary(BaseModel):
    """Resumen de mes"""

    year: int
    month: int
    sales: int
    revenue: float


class MonthlyComparison(BaseModel):
    """Comparación mensual"""

    current_month: MonthSummary
    previous_month: SalesPeriodSummary
    variation: VariationStats


# ========== ESQUEMAS DE ITEMS DE VENTA ==========


class SaleItemBase(BaseModel):
    company_product_id: int
    quantity: int = 1
    unit_price: float
    discount: float = 0.0
    notes: Optional[str] = None


class SaleItemCreate(SaleItemBase):
    pass


class SaleItemUpdate(BaseModel):
    quantity: Optional[int] = None
    unit_price: Optional[float] = None
    discount: Optional[float] = None
    notes: Optional[str] = None


class SaleItemResponse(SaleItemBase):
    id: int
    sale_id: int
    subtotal: float
    created_at: datetime

    class Config:
        from_attributes = True


class SaleItemWithProductDetails(SaleItemResponse):
    """Item de venta con detalles del producto"""

    company_product: "CompanyProductWithDetails"

    class Config:
        from_attributes = True


# ========== ESQUEMAS DE VENTAS ==========


class SaleBase(BaseModel):
    customer_id: Optional[int] = None
    sale_number: Optional[str] = None
    payment_method: PaymentMethod = PaymentMethod.EFECTIVO
    notes: Optional[str] = None


class SaleCreate(SaleBase):
    """Crear nueva venta (carrito vacío)"""

    pass


class SaleUpdate(BaseModel):
    """Actualizar información general de la venta"""

    customer_id: Optional[int] = None
    sale_number: Optional[str] = None
    payment_method: Optional[PaymentMethod] = None
    tax: Optional[float] = None
    discount: Optional[float] = None
    notes: Optional[str] = None


class SaleResponse(SaleBase):
    id: int
    company_id: int
    cashier_id: int
    sale_date: datetime
    subtotal: float
    tax: float
    discount: float
    total: float
    status: SaleStatus
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SaleWithItems(SaleResponse):
    """Venta con sus items"""

    items: List[SaleItemResponse] = []

    class Config:
        from_attributes = True


class SaleWithFullDetails(SaleResponse):
    """Venta con items y detalles completos de productos"""

    items: List[SaleItemWithProductDetails] = []
    customer: Optional[CustomerResponse] = None
    cashier: Optional[UserResponse] = None

    class Config:
        from_attributes = True


# ========== ESQUEMAS PARA OPERACIONES ESPECIALES ==========


class AddItemToSale(BaseModel):
    """Agregar item a una venta (carrito)"""

    company_product_id: int
    quantity: int = 1
    discount: float = 0.0
    notes: Optional[str] = None


class UpdateSaleStatus(BaseModel):
    """Cambiar estado de la venta"""

    status: SaleStatus


class CompleteSale(BaseModel):
    """Completar/cerrar una venta"""

    payment_method: Optional[PaymentMethod] = None
    tax: Optional[float] = None
    discount: Optional[float] = None
    notes: Optional[str] = None
