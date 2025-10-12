from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import timedelta
import models
import schemas
import crud
import crud_companies
import crud_products
import auth
from database import engine, get_db
from config import ACCESS_TOKEN_EXPIRE_MINUTES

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
    """Agregar un producto a una empresa (Requiere autenticación)"""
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
