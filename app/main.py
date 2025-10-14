from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import timedelta
from app import models
from app import schemas
from app.crud import crud_base as crud
from app.crud import crud_companies
from app.crud import crud_products
from app.crud import crud_customers
from app.crud import crud_sales
from app.crud import crud_reports
from app.core import auth
from app.core.database import engine, get_db
from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES

# Crear las tablas en la base de datos
models.Base.metadata.create_all(bind=engine)

# Metadata de tags para organizar la documentación
tags_metadata = [
    {
        "name": "General",
        "description": "Endpoints generales del sistema",
    },
    {
        "name": "Autenticación",
        "description": "Gestión de autenticación y tokens JWT",
    },
    {
        "name": "Usuarios",
        "description": "Gestión de usuarios del sistema",
    },
    {
        "name": "Empresas",
        "description": "Gestión de empresas y organizaciones",
    },
    {
        "name": "Planes de Suscripción",
        "description": "Gestión de planes y características de suscripción",
    },
    {
        "name": "Productos",
        "description": "Catálogo maestro de productos compartido",
    },
    {
        "name": "Productos por Empresa",
        "description": "Gestión de inventario y productos específicos por empresa",
    },
    {
        "name": "Clientes",
        "description": "Catálogo maestro de clientes compartido",
    },
    {
        "name": "Clientes por Empresa",
        "description": "Gestión de clientes y relaciones específicas por empresa",
    },
    {
        "name": "Configuración",
        "description": "Catálogos de países y tipos de documento",
    },
    {
        "name": "Ventas",
        "description": "Sistema de ventas y transacciones (carrito de compras)",
    },
    {
        "name": "Reportes",
        "description": "Reportes y estadísticas del negocio",
    },
]


# Crear la instancia de FastAPI
app = FastAPI(
    title="Karat API",
    description="Sistema de gestión para pequeños y medianos emprendedores",
    version="1.0.0",
    openapi_tags=tags_metadata,
)

# Configurar CORS para permitir peticiones desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especifica los dominios exactos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Ruta de bienvenida
@app.get("/", tags=["General"])
async def root():
    return {"message": "¡Bienvenido a Karat API!"}


# Ruta de salud
@app.get("/health", tags=["General"])
async def health_check():
    return {"status": "healthy", "service": "karat"}


# ========== ENDPOINTS DE AUTENTICACIÓN ==========


@app.post("/auth/login", response_model=schemas.Token, tags=["Autenticación"])
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    """
    Iniciar sesión con username y password.
    Retorna un token JWT de acceso.
    """
    # Autenticar usuario
    user = crud.authenticate_user(db, form_data.username, form_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario inactivo"
        )

    # Crear token de acceso
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


@app.post(
    "/auth/register",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Autenticación"],
)
async def register(user_data: schemas.UserRegister, db: Session = Depends(get_db)):
    """
    Registrar un nuevo usuario sin empresa.
    Similar a crear usuario pero sin requerir autenticación.
    """
    # Verificar si el username ya existe
    db_user = crud.get_user_by_username(db, username=user_data.username)
    if db_user:
        raise HTTPException(status_code=400, detail="El username ya está registrado")

    # Verificar si el email ya existe
    db_user = crud.get_user_by_email(db, email=user_data.email)
    if db_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    # Crear el usuario
    user_create = schemas.UserCreate(
        username=user_data.username,
        email=user_data.email,
        nombre=user_data.nombre,
        apellido=user_data.apellido,
        password=user_data.password,
        company_id=None,
        role=models.UserRole.EMPLOYEE,
    )

    return crud.create_user(db=db, user=user_create)


@app.get("/auth/me", response_model=schemas.UserResponse, tags=["Autenticación"])
async def get_current_user_info(
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Obtener información del usuario actualmente autenticado.
    Requiere token JWT válido.
    """
    return current_user


# ========== ENDPOINTS DE USUARIOS ==========


@app.post(
    "/users/",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Usuarios"],
)
def create_user(
    user: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Crear un nuevo usuario (Requiere permisos de Admin/Owner)"""
    # Verificar si el username ya existe
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="El username ya está registrado")

    # Verificar si el email ya existe
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    return crud.create_user(db=db, user=user)


@app.get("/users/", response_model=List[schemas.UserResponse], tags=["Usuarios"])
def read_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener lista de usuarios (Requiere autenticación)"""
    users = crud.get_users(db, skip=skip, limit=limit)
    return users


@app.get("/users/{user_id}", response_model=schemas.UserResponse, tags=["Usuarios"])
def read_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener un usuario por ID (Requiere autenticación)"""
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return db_user


@app.put("/users/{user_id}", response_model=schemas.UserResponse, tags=["Usuarios"])
def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Actualizar un usuario (Requiere autenticación - solo puede actualizar su propio usuario o ser Admin)"""
    # Verificar si el usuario puede actualizar (es el mismo o es admin)
    if current_user.id != user_id and current_user.role not in [
        models.UserRole.ADMIN,
        models.UserRole.OWNER,
    ]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para actualizar este usuario",
        )

    db_user = crud.update_user(db, user_id=user_id, user_update=user_update)
    if db_user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return db_user


@app.delete("/users/{user_id}", tags=["Usuarios"])
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Eliminar un usuario (Requiere permisos de Admin/Owner)"""
    success = crud.delete_user(db, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {"message": "Usuario eliminado exitosamente"}


# ========== ENDPOINTS DE EMPRESAS ==========


@app.post(
    "/companies/",
    response_model=schemas.CompanyResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Empresas"],
)
def create_company(
    company: schemas.CompanyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Crear una nueva empresa (Requiere autenticación)"""
    # Verificar si el email ya existe
    db_company = crud_companies.get_company_by_email(db, email=company.email)
    if db_company:
        raise HTTPException(
            status_code=400, detail="El email de la empresa ya está registrado"
        )

    # Verificar que el plan de suscripción existe
    db_plan = crud_companies.get_subscription_plan(
        db, plan_id=company.subscription_plan_id
    )
    if not db_plan:
        raise HTTPException(
            status_code=400, detail="El plan de suscripción especificado no existe"
        )

    return crud_companies.create_company(db=db, company=company)


@app.get("/companies/", response_model=List[schemas.CompanyResponse], tags=["Empresas"])
def read_companies(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener lista de empresas (Requiere autenticación)"""
    companies = crud_companies.get_companies(db, skip=skip, limit=limit)
    return companies


@app.get(
    "/companies/{company_id}",
    response_model=schemas.CompanyWithPlanResponse,
    tags=["Empresas"],
)
def read_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener una empresa por ID con su plan y usuarios (Requiere autenticación)"""
    db_company = crud_companies.get_company(db, company_id=company_id)
    if db_company is None:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    return db_company


@app.put(
    "/companies/{company_id}", response_model=schemas.CompanyResponse, tags=["Empresas"]
)
def update_company(
    company_id: int,
    company_update: schemas.CompanyUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Actualizar una empresa (Requiere permisos de Admin/Owner)"""
    db_company = crud_companies.update_company(
        db, company_id=company_id, company_update=company_update
    )
    if db_company is None:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    return db_company


@app.delete("/companies/{company_id}", tags=["Empresas"])
def delete_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_owner_user),
):
    """Eliminar una empresa (Requiere permisos de Owner)"""
    success = crud_companies.delete_company(db, company_id=company_id)
    if not success:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    return {"message": "Empresa eliminada exitosamente"}


# ========== ENDPOINTS DE PLANES DE SUSCRIPCIÓN ==========


@app.post(
    "/subscription-plans/",
    response_model=schemas.SubscriptionPlanResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Planes de Suscripción"],
)
def create_subscription_plan(
    plan: schemas.SubscriptionPlanCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Crear un nuevo plan de suscripción (Requiere permisos de Admin/Owner)"""
    # Verificar si el nombre del plan ya existe
    existing_plan = crud_companies.get_subscription_plan_by_type(
        db, plan_type=plan.plan_type.value
    )
    if existing_plan:
        raise HTTPException(
            status_code=400,
            detail=f"Ya existe un plan de tipo '{plan.plan_type.value}'",
        )

    # Verificar si el nombre ya existe
    existing_plan_by_name = (
        db.query(models.SubscriptionPlan)
        .filter(models.SubscriptionPlan.name == plan.name)
        .first()
    )
    if existing_plan_by_name:
        raise HTTPException(status_code=400, detail="Ya existe un plan con ese nombre")

    return crud_companies.create_subscription_plan(db=db, plan=plan)


@app.get(
    "/subscription-plans/",
    response_model=List[schemas.SubscriptionPlanResponse],
    tags=["Planes de Suscripción"],
)
def read_subscription_plans(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Obtener lista de planes de suscripción"""
    plans = crud_companies.get_subscription_plans(db, skip=skip, limit=limit)
    return plans


@app.get(
    "/subscription-plans/{plan_id}",
    response_model=schemas.SubscriptionPlanResponse,
    tags=["Planes de Suscripción"],
)
def read_subscription_plan(plan_id: int, db: Session = Depends(get_db)):
    """Obtener un plan de suscripción por ID"""
    db_plan = crud_companies.get_subscription_plan(db, plan_id=plan_id)
    if db_plan is None:
        raise HTTPException(status_code=404, detail="Plan de suscripción no encontrado")
    return db_plan


@app.get(
    "/subscription-plans/type/{plan_type}",
    response_model=schemas.SubscriptionPlanResponse,
    tags=["Planes de Suscripción"],
)
def read_subscription_plan_by_type(plan_type: str, db: Session = Depends(get_db)):
    """Obtener un plan de suscripción por tipo"""
    db_plan = crud_companies.get_subscription_plan_by_type(db, plan_type=plan_type)
    if db_plan is None:
        raise HTTPException(status_code=404, detail="Plan de suscripción no encontrado")
    return db_plan


@app.put(
    "/subscription-plans/{plan_id}",
    response_model=schemas.SubscriptionPlanResponse,
    tags=["Planes de Suscripción"],
)
def update_subscription_plan(
    plan_id: int,
    plan_update: schemas.SubscriptionPlanUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Actualizar un plan de suscripción (Requiere permisos de Admin/Owner)"""
    db_plan = crud_companies.update_subscription_plan(
        db, plan_id=plan_id, plan_update=plan_update
    )
    if db_plan is None:
        raise HTTPException(status_code=404, detail="Plan de suscripción no encontrado")
    return db_plan


@app.delete("/subscription-plans/{plan_id}", tags=["Planes de Suscripción"])
def delete_subscription_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Eliminar un plan de suscripción (Requiere permisos de Admin/Owner)"""
    # Verificar que no haya empresas usando este plan
    db_plan = crud_companies.get_subscription_plan(db, plan_id=plan_id)
    if not db_plan:
        raise HTTPException(status_code=404, detail="Plan de suscripción no encontrado")

    if db_plan.companies:
        raise HTTPException(
            status_code=400,
            detail=f"No se puede eliminar el plan porque {len(db_plan.companies)} empresa(s) lo están usando",
        )

    success = crud_companies.delete_subscription_plan(db, plan_id=plan_id)
    if not success:
        raise HTTPException(status_code=404, detail="Plan de suscripción no encontrado")
    return {"message": "Plan de suscripción eliminado exitosamente"}


# ========== ENDPOINTS DE CARACTERÍSTICAS DE PLANES ==========


@app.post(
    "/subscription-plans/{plan_id}/features",
    response_model=schemas.PlanFeatureResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Planes de Suscripción"],
)
def create_plan_feature(
    plan_id: int,
    feature: schemas.PlanFeatureCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Crear una nueva característica para un plan (Requiere permisos de Admin/Owner)"""
    # Verificar que el plan existe
    db_plan = crud_companies.get_subscription_plan(db, plan_id=plan_id)
    if not db_plan:
        raise HTTPException(status_code=404, detail="Plan de suscripción no encontrado")

    return crud_companies.create_plan_feature(db=db, plan_id=plan_id, feature=feature)


@app.get(
    "/subscription-plans/{plan_id}/features",
    response_model=List[schemas.PlanFeatureResponse],
    tags=["Planes de Suscripción"],
)
def read_plan_features(plan_id: int, db: Session = Depends(get_db)):
    """Obtener todas las características de un plan"""
    # Verificar que el plan existe
    db_plan = crud_companies.get_subscription_plan(db, plan_id=plan_id)
    if not db_plan:
        raise HTTPException(status_code=404, detail="Plan de suscripción no encontrado")

    return crud_companies.get_plan_features(db, plan_id=plan_id)


@app.get(
    "/subscription-plans/{plan_id}/features/{feature_id}",
    response_model=schemas.PlanFeatureResponse,
    tags=["Planes de Suscripción"],
)
def read_plan_feature(plan_id: int, feature_id: int, db: Session = Depends(get_db)):
    """Obtener una característica específica de un plan"""
    db_feature = crud_companies.get_plan_feature(db, feature_id=feature_id)
    if not db_feature:
        raise HTTPException(
            status_code=404, detail="Característica de plan no encontrada"
        )

    if db_feature.plan_id != plan_id:
        raise HTTPException(
            status_code=400,
            detail="La característica no pertenece al plan especificado",
        )

    return db_feature


@app.put(
    "/subscription-plans/{plan_id}/features/{feature_id}",
    response_model=schemas.PlanFeatureResponse,
    tags=["Planes de Suscripción"],
)
def update_plan_feature(
    plan_id: int,
    feature_id: int,
    feature_update: schemas.PlanFeatureCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Actualizar una característica de un plan (Requiere permisos de Admin/Owner)"""
    db_feature = crud_companies.get_plan_feature(db, feature_id=feature_id)
    if not db_feature:
        raise HTTPException(
            status_code=404, detail="Característica de plan no encontrada"
        )

    if db_feature.plan_id != plan_id:
        raise HTTPException(
            status_code=400,
            detail="La característica no pertenece al plan especificado",
        )

    updated_feature = crud_companies.update_plan_feature(
        db, feature_id=feature_id, feature_update=feature_update
    )
    return updated_feature


@app.delete(
    "/subscription-plans/{plan_id}/features/{feature_id}",
    tags=["Planes de Suscripción"],
)
def delete_plan_feature(
    plan_id: int,
    feature_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Eliminar una característica de un plan (Requiere permisos de Admin/Owner)"""
    db_feature = crud_companies.get_plan_feature(db, feature_id=feature_id)
    if not db_feature:
        raise HTTPException(
            status_code=404, detail="Característica de plan no encontrada"
        )

    if db_feature.plan_id != plan_id:
        raise HTTPException(
            status_code=400,
            detail="La característica no pertenece al plan especificado",
        )

    success = crud_companies.delete_plan_feature(db, feature_id=feature_id)
    if not success:
        raise HTTPException(
            status_code=404, detail="Característica de plan no encontrada"
        )
    return {"message": "Característica eliminada exitosamente"}


# ========== ENDPOINTS DE USUARIOS POR EMPRESA ==========


@app.get(
    "/companies/{company_id}/users",
    response_model=List[schemas.UserResponse],
    tags=["Empresas"],
)
def read_company_users(
    company_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener usuarios de una empresa específica (Requiere autenticación)"""
    # Verificar acceso del usuario (SUPERUSER puede ver todas las empresas)
    auth.verify_user_company_access(current_user, company_id)

    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    users = crud.get_users_by_company(db, company_id=company_id, skip=skip, limit=limit)
    return users


# ========== ENDPOINTS DE PRODUCTOS BASE (CATÁLOGO MAESTRO) ==========


@app.post(
    "/products/",
    response_model=schemas.ProductResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Productos"],
)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Crear un nuevo producto en el catálogo maestro (Requiere autenticación)"""
    # Verificar si el nombre ya existe
    existing_product = crud_products.get_product_by_name(db, name=product.name)
    if existing_product:
        raise HTTPException(
            status_code=400,
            detail=f"Ya existe un producto con el nombre '{product.name}'",
        )

    # Verificar si el código de barras ya existe
    if product.barcode:
        existing_barcode = crud_products.get_product_by_barcode(
            db, barcode=product.barcode
        )
        if existing_barcode:
            raise HTTPException(
                status_code=400,
                detail=f"Ya existe un producto con el código de barras '{product.barcode}'",
            )

    return crud_products.create_product(
        db=db, product=product, created_by=current_user.id
    )


@app.get("/products/", response_model=List[schemas.ProductResponse], tags=["Productos"])
def read_products(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Listar productos del catálogo maestro (Público)"""
    products = crud_products.get_products(
        db, skip=skip, limit=limit, category=category, search=search
    )
    return products


@app.get(
    "/products/{product_id}",
    response_model=schemas.ProductWithCompanies,
    tags=["Productos"],
)
def read_product(product_id: int, db: Session = Depends(get_db)):
    """Obtener un producto específico con las empresas que lo usan (Público)"""
    db_product = crud_products.get_product(db, product_id=product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return db_product


@app.put(
    "/products/{product_id}", response_model=schemas.ProductResponse, tags=["Productos"]
)
def update_product(
    product_id: int,
    product_update: schemas.ProductUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Actualizar un producto del catálogo maestro (Requiere autenticación)"""
    db_product = crud_products.update_product(
        db, product_id=product_id, product_update=product_update
    )
    if db_product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return db_product


@app.delete("/products/{product_id}", tags=["Productos"])
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Eliminar un producto del catálogo maestro (Requiere permisos de Admin/Owner)"""
    success = crud_products.delete_product(db, product_id=product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"message": "Producto eliminado exitosamente"}


# ========== ENDPOINTS DE PRODUCTOS POR EMPRESA ==========


@app.post(
    "/companies/{company_id}/products",
    response_model=schemas.CompanyProductWithDetails,
    status_code=status.HTTP_201_CREATED,
    tags=["Productos por Empresa"],
)
def add_product_to_company(
    company_id: int,
    company_product: schemas.CompanyProductCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Agregar un producto a una empresa con precio y stock (Requiere autenticación)"""
    # Verificar acceso del usuario (SUPERUSER puede modificar todas las empresas)
    auth.verify_user_company_access(current_user, company_id)

    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Verificar que el producto base existe
    db_product = crud_products.get_product(db, product_id=company_product.product_id)
    if not db_product:
        raise HTTPException(
            status_code=404, detail="Producto no encontrado en el catálogo"
        )

    # Verificar que la empresa no tenga ya este producto
    existing = crud_products.get_company_product_by_product_and_company(
        db, product_id=company_product.product_id, company_id=company_id
    )
    if existing:
        raise HTTPException(
            status_code=400,
            detail="La empresa ya tiene este producto agregado",
        )

    return crud_products.create_company_product(
        db=db, company_id=company_id, company_product=company_product
    )


@app.get(
    "/companies/{company_id}/products",
    response_model=List[schemas.CompanyProductWithDetails],
    tags=["Productos por Empresa"],
)
def read_company_products(
    company_id: int,
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    search: Optional[str] = None,
    only_active: bool = True,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Listar productos de una empresa (Requiere autenticación)"""
    # Verificar acceso del usuario (SUPERUSER puede ver todas las empresas)
    auth.verify_user_company_access(current_user, company_id)

    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    products = crud_products.get_products_by_company(
        db,
        company_id=company_id,
        skip=skip,
        limit=limit,
        category=category,
        search=search,
        only_active=only_active,
    )
    return products


@app.get(
    "/companies/{company_id}/products/{company_product_id}",
    response_model=schemas.CompanyProductWithDetails,
    tags=["Productos por Empresa"],
)
def read_company_product(
    company_id: int,
    company_product_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener un producto específico de una empresa (Requiere autenticación)"""
    db_company_product = crud_products.get_company_product(
        db, company_product_id=company_product_id
    )
    if not db_company_product:
        raise HTTPException(status_code=404, detail="Producto de empresa no encontrado")

    if db_company_product.company_id != company_id:
        raise HTTPException(
            status_code=400,
            detail="El producto no pertenece a la empresa especificada",
        )

    return db_company_product


@app.put(
    "/companies/{company_id}/products/{company_product_id}",
    response_model=schemas.CompanyProductWithDetails,
    tags=["Productos por Empresa"],
)
def update_company_product(
    company_id: int,
    company_product_id: int,
    company_product_update: schemas.CompanyProductUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Actualizar información de un producto de empresa (Requiere autenticación)"""
    db_company_product = crud_products.get_company_product(
        db, company_product_id=company_product_id
    )
    if not db_company_product:
        raise HTTPException(status_code=404, detail="Producto de empresa no encontrado")

    if db_company_product.company_id != company_id:
        raise HTTPException(
            status_code=400,
            detail="El producto no pertenece a la empresa especificada",
        )

    updated_product = crud_products.update_company_product(
        db,
        company_product_id=company_product_id,
        company_product_update=company_product_update,
    )
    return updated_product


@app.patch(
    "/companies/{company_id}/products/{company_product_id}/stock",
    tags=["Productos por Empresa"],
)
def update_product_stock(
    company_id: int,
    company_product_id: int,
    quantity: int,
    operation: str = "set",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Actualizar stock de un producto (Requiere autenticación)

    Operations: 'add', 'subtract', 'set'
    """
    if operation not in ["add", "subtract", "set"]:
        raise HTTPException(
            status_code=400,
            detail="Operación inválida. Use: 'add', 'subtract' o 'set'",
        )

    db_company_product = crud_products.get_company_product(
        db, company_product_id=company_product_id
    )
    if not db_company_product:
        raise HTTPException(status_code=404, detail="Producto de empresa no encontrado")

    if db_company_product.company_id != company_id:
        raise HTTPException(
            status_code=400,
            detail="El producto no pertenece a la empresa especificada",
        )

    updated_product = crud_products.update_company_product_stock(
        db,
        company_product_id=company_product_id,
        quantity=quantity,
        operation=operation,
    )

    return {
        "message": "Stock actualizado exitosamente",
        "new_stock": updated_product.stock,
        "product_id": updated_product.product_id,
    }


@app.delete(
    "/companies/{company_id}/products/{company_product_id}",
    tags=["Productos por Empresa"],
)
def delete_company_product(
    company_id: int,
    company_product_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Eliminar un producto de una empresa (Requiere autenticación)"""
    db_company_product = crud_products.get_company_product(
        db, company_product_id=company_product_id
    )
    if not db_company_product:
        raise HTTPException(status_code=404, detail="Producto de empresa no encontrado")

    if db_company_product.company_id != company_id:
        raise HTTPException(
            status_code=400,
            detail="El producto no pertenece a la empresa especificada",
        )

    success = crud_products.delete_company_product(
        db, company_product_id=company_product_id
    )
    if not success:
        raise HTTPException(status_code=404, detail="Producto de empresa no encontrado")
    return {"message": "Producto eliminado de la empresa exitosamente"}


@app.get(
    "/companies/{company_id}/products/alerts/low-stock",
    response_model=List[schemas.CompanyProductWithDetails],
    tags=["Productos por Empresa"],
)
def get_low_stock_products(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener productos con stock bajo (Requiere autenticación)"""
    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    low_stock_products = crud_products.get_low_stock_products(db, company_id=company_id)
    return low_stock_products


# ========== ENDPOINTS DE CLIENTES BASE (CATÁLOGO MAESTRO) ==========


@app.post(
    "/customers/",
    response_model=schemas.CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Clientes"],
)
def create_customer(
    customer: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Crear un nuevo cliente en el catálogo maestro (Requiere autenticación)"""
    # Verificar si el email ya existe (si se proporciona)
    if customer.email:
        existing_customer = crud_customers.get_customer_by_email(
            db, email=customer.email
        )
        if existing_customer:
            raise HTTPException(
                status_code=400,
                detail=f"Ya existe un cliente con el email '{customer.email}'",
            )

    # Verificar documento internacional (si se proporcionan los 3 campos)
    if (
        customer.country_code
        and customer.document_type_code
        and customer.document_number
    ):
        # Validar que el país existe
        country = crud_customers.get_country(db, country_code=customer.country_code)
        if not country:
            raise HTTPException(
                status_code=400,
                detail=f"El código de país '{customer.country_code}' no es válido",
            )

        # Validar que el tipo de documento sea válido para ese país
        is_valid_doc_type = crud_customers.validate_document_type(
            db,
            country_code=customer.country_code,
            document_type_code=customer.document_type_code,
        )
        if not is_valid_doc_type:
            raise HTTPException(
                status_code=400,
                detail=f"El tipo de documento '{customer.document_type_code}' no es válido para {country.name}",
            )

        # Verificar que no exista el documento
        existing_doc = crud_customers.get_customer_by_international_document(
            db,
            country_code=customer.country_code,
            document_type_code=customer.document_type_code,
            document_number=customer.document_number,
        )
        if existing_doc:
            raise HTTPException(
                status_code=400,
                detail=f"Ya existe un cliente con el documento {customer.country_code}-{customer.document_type_code}-{customer.document_number}",
            )

    # Validación legacy (si se usa el campo antiguo)
    elif customer.document_id:
        existing_doc = crud_customers.get_customer_by_document(
            db, document_id=customer.document_id
        )
        if existing_doc:
            raise HTTPException(
                status_code=400,
                detail=f"Ya existe un cliente con el documento '{customer.document_id}'",
            )

    return crud_customers.create_customer(
        db=db, customer=customer, created_by=current_user.id
    )


@app.get(
    "/customers/", response_model=List[schemas.CustomerResponse], tags=["Clientes"]
)
def read_customers(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    only_active: bool = True,
    db: Session = Depends(get_db),
):
    """Listar clientes del catálogo maestro (Público - para búsqueda rápida)"""
    customers = crud_customers.get_customers(
        db, skip=skip, limit=limit, search=search, only_active=only_active
    )
    return customers


@app.get(
    "/customers/with-companies",
    response_model=List[schemas.CustomerWithCompanies],
    tags=["Clientes"],
)
def read_customers_with_companies(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    only_active: bool = True,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Listar todos los clientes con las empresas donde han comprado (Requiere autenticación)"""
    customers = crud_customers.get_customers(
        db, skip=skip, limit=limit, search=search, only_active=only_active
    )
    return customers


@app.get(
    "/customers/search",
    response_model=List[schemas.CustomerResponse],
    tags=["Clientes"],
)
def search_customers(
    query: str,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Buscar clientes por nombre, email o teléfono (Requiere autenticación)"""
    customers = crud_customers.get_customers(db, skip=0, limit=limit, search=query)
    return customers


@app.get(
    "/customers/{customer_id}",
    response_model=schemas.CustomerWithCompanies,
    tags=["Clientes"],
)
def read_customer(customer_id: int, db: Session = Depends(get_db)):
    """Obtener un cliente específico con las empresas donde ha comprado (Público)"""
    db_customer = crud_customers.get_customer(db, customer_id=customer_id)
    if db_customer is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return db_customer


@app.put(
    "/customers/{customer_id}",
    response_model=schemas.CustomerResponse,
    tags=["Clientes"],
)
def update_customer(
    customer_id: int,
    customer_update: schemas.CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Actualizar un cliente del catálogo maestro (Requiere autenticación)"""
    db_customer = crud_customers.update_customer(
        db, customer_id=customer_id, customer_update=customer_update
    )
    if db_customer is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return db_customer


@app.delete("/customers/{customer_id}", tags=["Clientes"])
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_admin_user),
):
    """Eliminar un cliente del catálogo maestro (Requiere permisos de Admin/Owner)"""
    success = crud_customers.delete_customer(db, customer_id=customer_id)
    if not success:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return {"message": "Cliente eliminado exitosamente"}


# ========== ENDPOINTS DE CLIENTES POR EMPRESA ==========


@app.post(
    "/companies/{company_id}/customers",
    response_model=schemas.CompanyCustomerWithDetails,
    status_code=status.HTTP_201_CREATED,
    tags=["Clientes por Empresa"],
)
def add_customer_to_company(
    company_id: int,
    company_customer: schemas.CompanyCustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Asociar un cliente a una empresa (Requiere autenticación)"""
    # Verificar acceso del usuario (SUPERUSER puede modificar todas las empresas)
    auth.verify_user_company_access(current_user, company_id)

    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Verificar que el cliente base existe
    db_customer = crud_customers.get_customer(
        db, customer_id=company_customer.customer_id
    )
    if not db_customer:
        raise HTTPException(
            status_code=404, detail="Cliente no encontrado en el catálogo"
        )

    # Verificar que la empresa no tenga ya este cliente
    existing = crud_customers.get_company_customer_by_customer_and_company(
        db, customer_id=company_customer.customer_id, company_id=company_id
    )
    if existing:
        raise HTTPException(
            status_code=400,
            detail="La empresa ya tiene este cliente asociado",
        )

    return crud_customers.create_company_customer(
        db=db, company_id=company_id, company_customer=company_customer
    )


@app.get(
    "/companies/{company_id}/customers",
    response_model=List[schemas.CompanyCustomerWithDetails],
    tags=["Clientes por Empresa"],
)
def read_company_customers(
    company_id: int,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    only_active: bool = True,
    only_vip: bool = False,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Listar clientes de una empresa (Requiere autenticación)"""
    # Verificar acceso del usuario (SUPERUSER puede ver todas las empresas)
    auth.verify_user_company_access(current_user, company_id)

    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    customers = crud_customers.get_customers_by_company(
        db,
        company_id=company_id,
        skip=skip,
        limit=limit,
        search=search,
        only_active=only_active,
        only_vip=only_vip,
    )
    return customers


@app.get(
    "/companies/{company_id}/customers/{company_customer_id}",
    response_model=schemas.CompanyCustomerWithDetails,
    tags=["Clientes por Empresa"],
)
def read_company_customer(
    company_id: int,
    company_customer_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener un cliente específico de una empresa (Requiere autenticación)"""
    db_company_customer = crud_customers.get_company_customer(
        db, company_customer_id=company_customer_id
    )
    if not db_company_customer:
        raise HTTPException(status_code=404, detail="Cliente de empresa no encontrado")

    if db_company_customer.company_id != company_id:
        raise HTTPException(
            status_code=400,
            detail="El cliente no pertenece a la empresa especificada",
        )

    return db_company_customer


@app.put(
    "/companies/{company_id}/customers/{company_customer_id}",
    response_model=schemas.CompanyCustomerWithDetails,
    tags=["Clientes por Empresa"],
)
def update_company_customer(
    company_id: int,
    company_customer_id: int,
    company_customer_update: schemas.CompanyCustomerUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Actualizar información de un cliente de empresa (Requiere autenticación)"""
    db_company_customer = crud_customers.get_company_customer(
        db, company_customer_id=company_customer_id
    )
    if not db_company_customer:
        raise HTTPException(status_code=404, detail="Cliente de empresa no encontrado")

    if db_company_customer.company_id != company_id:
        raise HTTPException(
            status_code=400,
            detail="El cliente no pertenece a la empresa especificada",
        )

    updated_customer = crud_customers.update_company_customer(
        db,
        company_customer_id=company_customer_id,
        company_customer_update=company_customer_update,
    )
    return updated_customer


@app.delete(
    "/companies/{company_id}/customers/{company_customer_id}",
    tags=["Clientes por Empresa"],
)
def delete_company_customer(
    company_id: int,
    company_customer_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Desasociar un cliente de una empresa (Requiere autenticación)"""
    db_company_customer = crud_customers.get_company_customer(
        db, company_customer_id=company_customer_id
    )
    if not db_company_customer:
        raise HTTPException(status_code=404, detail="Cliente de empresa no encontrado")

    if db_company_customer.company_id != company_id:
        raise HTTPException(
            status_code=400,
            detail="El cliente no pertenece a la empresa especificada",
        )

    success = crud_customers.delete_company_customer(
        db, company_customer_id=company_customer_id
    )
    if not success:
        raise HTTPException(status_code=404, detail="Cliente de empresa no encontrado")
    return {"message": "Cliente desasociado de la empresa exitosamente"}


@app.get(
    "/companies/{company_id}/customers/vip",
    response_model=List[schemas.CompanyCustomerWithDetails],
    tags=["Clientes por Empresa"],
)
def get_vip_customers(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener clientes VIP de una empresa (Requiere autenticación)"""
    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    vip_customers = crud_customers.get_vip_customers(db, company_id=company_id)
    return vip_customers


@app.get(
    "/companies/{company_id}/customers/top",
    response_model=List[schemas.CompanyCustomerWithDetails],
    tags=["Clientes por Empresa"],
)
def get_top_customers(
    company_id: int,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener los mejores clientes por total gastado (Requiere autenticación)"""
    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    top_customers = crud_customers.get_top_customers(
        db, company_id=company_id, limit=limit
    )
    return top_customers


@app.get(
    "/companies/{company_id}/customers/blocked",
    response_model=List[schemas.CompanyCustomerWithDetails],
    tags=["Clientes por Empresa"],
)
def get_blocked_customers(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener clientes bloqueados de una empresa (Requiere autenticación)"""
    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    blocked_customers = crud_customers.get_blocked_customers(db, company_id=company_id)
    return blocked_customers


# ========== ENDPOINTS DE CONFIGURACIÓN (PAÍSES Y TIPOS DE DOCUMENTO) ==========


@app.get(
    "/config/countries",
    response_model=List[schemas.CountryWithDocumentTypes],
    tags=["Configuración"],
)
def list_countries(
    only_active: bool = True,
    db: Session = Depends(get_db),
):
    """Listar países disponibles con sus tipos de documento (Público)"""
    countries = crud_customers.get_countries(db, only_active=only_active)
    return countries


@app.get(
    "/config/countries/{country_code}",
    response_model=schemas.CountryWithDocumentTypes,
    tags=["Configuración"],
)
def get_country_info(
    country_code: str,
    db: Session = Depends(get_db),
):
    """Obtener información de un país específico con sus tipos de documento (Público)"""
    country = crud_customers.get_country(db, country_code=country_code.upper())
    if not country:
        raise HTTPException(status_code=404, detail="País no encontrado")
    return country


@app.get(
    "/config/countries/{country_code}/document-types",
    response_model=List[schemas.DocumentTypeResponse],
    tags=["Configuración"],
)
def list_document_types(
    country_code: str,
    only_active: bool = True,
    db: Session = Depends(get_db),
):
    """Listar tipos de documento de un país específico (Público)"""
    # Verificar que el país existe
    country = crud_customers.get_country(db, country_code=country_code.upper())
    if not country:
        raise HTTPException(status_code=404, detail="País no encontrado")

    document_types = crud_customers.get_document_types_by_country(
        db, country_code=country_code.upper(), only_active=only_active
    )
    return document_types


# ========== ENDPOINTS DE VENTAS ==========


@app.post(
    "/companies/{company_id}/sales",
    response_model=schemas.SaleResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Ventas"],
)
def create_sale(
    company_id: int,
    sale: schemas.SaleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Crear una nueva venta (carrito vacío)
    - Inicia con estado PENDIENTE
    - Se pueden agregar productos posteriormente
    """
    # Verificar acceso del usuario (SUPERUSER puede modificar todas las empresas)
    auth.verify_user_company_access(current_user, company_id)

    # Verificar que la empresa existe
    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Verificar que el cliente existe (si se proporciona)
    if sale.customer_id:
        customer = crud_customers.get_customer(db, customer_id=sale.customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Cliente no encontrado")

    # Crear la venta
    return crud_sales.create_sale(
        db, company_id=company_id, cashier_id=current_user.id, sale=sale
    )


@app.get(
    "/companies/{company_id}/sales",
    response_model=List[schemas.SaleWithItems],
    tags=["Ventas"],
)
def list_sales(
    company_id: int,
    skip: int = 0,
    limit: int = 100,
    status: Optional[models.SaleStatus] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Listar ventas de una empresa con filtros opcionales"""
    auth.verify_user_company_access(current_user, company_id)
    return crud_sales.get_sales_by_company(
        db, company_id=company_id, skip=skip, limit=limit, status=status
    )


@app.get(
    "/companies/{company_id}/sales/pending",
    response_model=List[schemas.SaleWithItems],
    tags=["Ventas"],
)
def list_pending_sales(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Listar todos los carritos abiertos (ventas pendientes) de una empresa"""
    auth.verify_user_company_access(current_user, company_id)
    return crud_sales.get_pending_sales(db, company_id=company_id)


@app.get(
    "/companies/{company_id}/sales/{sale_id}",
    response_model=schemas.SaleWithFullDetails,
    tags=["Ventas"],
)
def get_sale(
    company_id: int,
    sale_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener una venta específica con todos sus detalles"""
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")
    return sale


@app.put(
    "/companies/{company_id}/sales/{sale_id}",
    response_model=schemas.SaleResponse,
    tags=["Ventas"],
)
def update_sale(
    company_id: int,
    sale_id: int,
    sale_update: schemas.SaleUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Actualizar información general de una venta
    Solo se puede actualizar si está en estado PENDIENTE
    """
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    try:
        return crud_sales.update_sale(db, sale_id=sale_id, sale_update=sale_update)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete(
    "/companies/{company_id}/sales/{sale_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Ventas"],
)
def delete_sale(
    company_id: int,
    sale_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Eliminar una venta
    Solo se puede eliminar si está en estado PENDIENTE
    """
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    try:
        crud_sales.delete_sale(db, sale_id=sale_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ========== ENDPOINTS DE ITEMS DE VENTA (CARRITO) ==========


@app.post(
    "/companies/{company_id}/sales/{sale_id}/items",
    response_model=schemas.SaleItemResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Ventas"],
)
def add_item_to_sale(
    company_id: int,
    sale_id: int,
    item: schemas.AddItemToSale,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Agregar un producto al carrito (venta)
    - Solo se puede agregar si la venta está PENDIENTE
    - Valida stock disponible
    - Recalcula totales automáticamente
    """
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    try:
        return crud_sales.add_item_to_sale(db, sale_id=sale_id, item_data=item)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get(
    "/companies/{company_id}/sales/{sale_id}/items",
    response_model=List[schemas.SaleItemWithProductDetails],
    tags=["Ventas"],
)
def list_sale_items(
    company_id: int,
    sale_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Listar todos los items de una venta"""
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    return crud_sales.get_sale_items(db, sale_id=sale_id)


@app.put(
    "/companies/{company_id}/sales/{sale_id}/items/{item_id}",
    response_model=schemas.SaleItemResponse,
    tags=["Ventas"],
)
def update_sale_item(
    company_id: int,
    sale_id: int,
    item_id: int,
    item_update: schemas.SaleItemUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Actualizar un item del carrito
    Solo se puede actualizar si la venta está PENDIENTE
    """
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    item = crud_sales.get_sale_item(db, item_id=item_id)
    if not item or item.sale_id != sale_id:
        raise HTTPException(status_code=404, detail="Item no encontrado")

    try:
        return crud_sales.update_sale_item(db, item_id=item_id, item_update=item_update)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete(
    "/companies/{company_id}/sales/{sale_id}/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Ventas"],
)
def delete_sale_item(
    company_id: int,
    sale_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Eliminar un item del carrito
    Solo se puede eliminar si la venta está PENDIENTE
    """
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    item = crud_sales.get_sale_item(db, item_id=item_id)
    if not item or item.sale_id != sale_id:
        raise HTTPException(status_code=404, detail="Item no encontrado")

    try:
        crud_sales.delete_sale_item(db, item_id=item_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ========== OPERACIONES ESPECIALES DE VENTAS ==========


@app.post(
    "/companies/{company_id}/sales/{sale_id}/complete",
    response_model=schemas.SaleResponse,
    tags=["Ventas"],
)
def complete_sale(
    company_id: int,
    sale_id: int,
    complete_data: schemas.CompleteSale,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Completar/cerrar una venta
    - Cambia estado a COMPLETADA
    - Actualiza stock de productos
    - Actualiza estadísticas del cliente
    - Ya no se puede modificar después de completar
    """
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    try:
        return crud_sales.complete_sale(
            db,
            sale_id=sale_id,
            payment_method=complete_data.payment_method,
            tax=complete_data.tax,
            discount=complete_data.discount,
            notes=complete_data.notes,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post(
    "/companies/{company_id}/sales/{sale_id}/cancel",
    response_model=schemas.SaleResponse,
    tags=["Ventas"],
)
def cancel_sale(
    company_id: int,
    sale_id: int,
    reason: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Cancelar una venta
    - Si está COMPLETADA, restaura el stock
    - Cambia estado a CANCELADA
    """
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    try:
        return crud_sales.cancel_sale(db, sale_id=sale_id, reason=reason)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post(
    "/companies/{company_id}/sales/{sale_id}/refund",
    response_model=schemas.SaleResponse,
    tags=["Ventas"],
)
def refund_sale(
    company_id: int,
    sale_id: int,
    reason: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Reembolsar una venta
    - Solo se puede reembolsar si está COMPLETADA
    - Restaura stock
    - Revierte estadísticas del cliente
    """
    auth.verify_user_company_access(current_user, company_id)
    sale = crud_sales.get_sale(db, sale_id=sale_id)
    if not sale or sale.company_id != company_id:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    try:
        return crud_sales.refund_sale(db, sale_id=sale_id, reason=reason)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ========== ESTADÍSTICAS DE VENTAS ==========


@app.get(
    "/companies/{company_id}/sales/stats/daily",
    tags=["Ventas"],
)
def get_daily_stats(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Obtener estadísticas de ventas del día actual"""
    auth.verify_user_company_access(current_user, company_id)

    total = crud_sales.get_daily_sales_total(db, company_id=company_id)
    count = crud_sales.get_sales_count(
        db, company_id=company_id, status=models.SaleStatus.COMPLETADA
    )

    return {
        "total_sales": total,
        "transactions_count": count,
        "average_ticket": total / count if count > 0 else 0,
    }


# ========== ENDPOINTS DE REPORTES ==========


@app.get(
    "/companies/{company_id}/reports/daily",
    response_model=schemas.DailyReport,
    tags=["Reportes"],
)
def get_daily_report(
    company_id: int,
    report_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Reporte diario de ventas (Reemplaza la suma manual del cuaderno)
    - Total de ventas del día
    - Desglose por método de pago
    - Ticket promedio
    - Clientes atendidos
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Parsear fecha si se proporciona
    from datetime import date

    if report_date:
        try:
            parsed_date = date.fromisoformat(report_date)
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Formato de fecha inválido. Use: YYYY-MM-DD"
            )
    else:
        parsed_date = None

    return crud_reports.get_daily_sales_report(
        db, company_id=company_id, report_date=parsed_date
    )


@app.get(
    "/companies/{company_id}/reports/period",
    response_model=schemas.PeriodReport,
    tags=["Reportes"],
)
def get_period_report(
    company_id: int,
    start_date: str,
    end_date: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Reporte de ventas por rango de fechas
    - Total del período
    - Desglose diario
    - Comparativas
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Parsear fechas
    try:
        from datetime import datetime

        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Formato de fecha inválido. Use: YYYY-MM-DD o YYYY-MM-DD HH:MM:SS",
        )

    if start > end:
        raise HTTPException(
            status_code=400,
            detail="La fecha de inicio debe ser anterior a la fecha de fin",
        )

    return crud_reports.get_sales_by_period(
        db, company_id=company_id, start_date=start, end_date=end
    )


@app.get(
    "/companies/{company_id}/reports/products",
    response_model=schemas.ProductsReport,
    tags=["Reportes"],
)
def get_products_report(
    company_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Reporte de productos
    - Productos más vendidos
    - Valor del inventario
    - Alertas de stock
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Parsear fechas opcionales
    from datetime import datetime

    start = None
    end = None

    if start_date:
        try:
            start = datetime.fromisoformat(start_date)
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Formato de start_date inválido"
            )

    if end_date:
        try:
            end = datetime.fromisoformat(end_date)
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de end_date inválido")

    return crud_reports.get_products_report(
        db, company_id=company_id, start_date=start, end_date=end, limit=limit
    )


@app.get(
    "/companies/{company_id}/reports/customers",
    response_model=schemas.CustomersReport,
    tags=["Reportes"],
)
def get_customers_report(
    company_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Reporte de clientes
    - Clientes frecuentes
    - Clientes con mayor gasto
    - Nuevos vs recurrentes
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Parsear fechas opcionales
    from datetime import datetime

    start = None
    end = None

    if start_date:
        try:
            start = datetime.fromisoformat(start_date)
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Formato de start_date inválido"
            )

    if end_date:
        try:
            end = datetime.fromisoformat(end_date)
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de end_date inválido")

    return crud_reports.get_customers_report(
        db, company_id=company_id, start_date=start, end_date=end, limit=limit
    )


@app.get(
    "/companies/{company_id}/reports/dashboard",
    response_model=schemas.DashboardStats,
    tags=["Reportes"],
)
def get_dashboard(
    company_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Dashboard principal con todas las métricas clave
    - Ventas en tiempo real
    - Comparativa con período anterior
    - Alertas y resumen general
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Parsear fechas opcionales
    from datetime import datetime

    start = None
    end = None

    if start_date:
        try:
            start = datetime.fromisoformat(start_date)
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Formato de start_date inválido"
            )

    if end_date:
        try:
            end = datetime.fromisoformat(end_date)
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de end_date inválido")

    return crud_reports.get_dashboard_stats(
        db, company_id=company_id, start_date=start, end_date=end
    )


@app.get(
    "/companies/{company_id}/reports/hourly",
    response_model=List[schemas.HourlySales],
    tags=["Reportes"],
)
def get_hourly_sales(
    company_id: int,
    report_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Ventas por hora del día
    - Útil para identificar horas pico
    - Optimizar horarios de personal
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Parsear fecha
    from datetime import date

    if report_date:
        try:
            parsed_date = date.fromisoformat(report_date)
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Formato de fecha inválido. Use: YYYY-MM-DD"
            )
    else:
        parsed_date = None

    return crud_reports.get_sales_by_hour(
        db, company_id=company_id, report_date=parsed_date
    )


@app.get(
    "/companies/{company_id}/reports/categories",
    response_model=List[schemas.CategorySales],
    tags=["Reportes"],
)
def get_sales_by_category(
    company_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Ventas agrupadas por categoría de producto
    - Identificar categorías más rentables
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Parsear fechas opcionales
    from datetime import datetime

    start = None
    end = None

    if start_date:
        try:
            start = datetime.fromisoformat(start_date)
        except ValueError:
            raise HTTPException(
                status_code=400, detail="Formato de start_date inválido"
            )

    if end_date:
        try:
            end = datetime.fromisoformat(end_date)
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de end_date inválido")

    return crud_reports.get_sales_by_category(
        db, company_id=company_id, start_date=start, end_date=end
    )


@app.get(
    "/companies/{company_id}/reports/inventory",
    response_model=schemas.InventoryReport,
    tags=["Reportes"],
)
def get_inventory_report(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Reporte completo de inventario
    - Valor total del inventario
    - Productos sin stock / stock bajo
    - Potencial de ganancia
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    return crud_reports.get_inventory_report(db, company_id=company_id)


@app.get(
    "/companies/{company_id}/reports/monthly-comparison",
    response_model=schemas.MonthlyComparison,
    tags=["Reportes"],
)
def get_monthly_comparison(
    company_id: int,
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """
    Comparación del mes actual vs mes anterior
    - Variación porcentual
    - Tendencias
    """
    auth.verify_user_company_access(current_user, company_id)

    company = crud_companies.get_company(db, company_id=company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    if month < 1 or month > 12:
        raise HTTPException(status_code=400, detail="El mes debe estar entre 1 y 12")

    return crud_reports.get_monthly_comparison(
        db, company_id=company_id, year=year, month=month
    )
