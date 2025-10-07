from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
import crud
import crud_companies
from database import engine, get_db

# Crear las tablas en la base de datos
models.Base.metadata.create_all(bind=engine)

# Crear la instancia de FastAPI
app = FastAPI(
    title="Karat API", description="API para el proyecto Karat", version="1.0.0"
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
@app.get("/")
async def root():
    return {"message": "¡Bienvenido a Karat API!"}


# Ruta de salud
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "karat"}


# ========== ENDPOINTS DE USUARIOS ==========


@app.post(
    "/users/", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED
)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Crear un nuevo usuario"""
    # Verificar si el username ya existe
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="El username ya está registrado")

    # Verificar si el email ya existe
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    return crud.create_user(db=db, user=user)


@app.get("/users/", response_model=List[schemas.UserResponse])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtener lista de usuarios"""
    users = crud.get_users(db, skip=skip, limit=limit)
    return users


@app.get("/users/{user_id}", response_model=schemas.UserResponse)
def read_user(user_id: int, db: Session = Depends(get_db)):
    """Obtener un usuario por ID"""
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return db_user


@app.put("/users/{user_id}", response_model=schemas.UserResponse)
def update_user(
    user_id: int, user_update: schemas.UserUpdate, db: Session = Depends(get_db)
):
    """Actualizar un usuario"""
    db_user = crud.update_user(db, user_id=user_id, user_update=user_update)
    if db_user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return db_user


@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Eliminar un usuario"""
    success = crud.delete_user(db, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {"message": "Usuario eliminado exitosamente"}


# ========== ENDPOINTS DE EMPRESAS ==========


@app.post(
    "/companies/",
    response_model=schemas.CompanyResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_company(company: schemas.CompanyCreate, db: Session = Depends(get_db)):
    """Crear una nueva empresa"""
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


@app.get("/companies/", response_model=List[schemas.CompanyResponse])
def read_companies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtener lista de empresas"""
    companies = crud_companies.get_companies(db, skip=skip, limit=limit)
    return companies


@app.get("/companies/{company_id}", response_model=schemas.CompanyWithPlanResponse)
def read_company(company_id: int, db: Session = Depends(get_db)):
    """Obtener una empresa por ID con su plan y usuarios"""
    db_company = crud_companies.get_company(db, company_id=company_id)
    if db_company is None:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    return db_company


@app.put("/companies/{company_id}", response_model=schemas.CompanyResponse)
def update_company(
    company_id: int,
    company_update: schemas.CompanyUpdate,
    db: Session = Depends(get_db),
):
    """Actualizar una empresa"""
    db_company = crud_companies.update_company(
        db, company_id=company_id, company_update=company_update
    )
    if db_company is None:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    return db_company


@app.delete("/companies/{company_id}")
def delete_company(company_id: int, db: Session = Depends(get_db)):
    """Eliminar una empresa"""
    success = crud_companies.delete_company(db, company_id=company_id)
    if not success:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    return {"message": "Empresa eliminada exitosamente"}


# ========== ENDPOINTS DE PLANES DE SUSCRIPCIÓN ==========


@app.post(
    "/subscription-plans/",
    response_model=schemas.SubscriptionPlanResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_subscription_plan(
    plan: schemas.SubscriptionPlanCreate, db: Session = Depends(get_db)
):
    """Crear un nuevo plan de suscripción"""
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


@app.get("/subscription-plans/", response_model=List[schemas.SubscriptionPlanResponse])
def read_subscription_plans(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Obtener lista de planes de suscripción"""
    plans = crud_companies.get_subscription_plans(db, skip=skip, limit=limit)
    return plans


@app.get(
    "/subscription-plans/{plan_id}", response_model=schemas.SubscriptionPlanResponse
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
)
def read_subscription_plan_by_type(plan_type: str, db: Session = Depends(get_db)):
    """Obtener un plan de suscripción por tipo"""
    db_plan = crud_companies.get_subscription_plan_by_type(db, plan_type=plan_type)
    if db_plan is None:
        raise HTTPException(status_code=404, detail="Plan de suscripción no encontrado")
    return db_plan


# ========== ENDPOINTS DE USUARIOS POR EMPRESA ==========


@app.get("/companies/{company_id}/users", response_model=List[schemas.UserResponse])
def read_company_users(
    company_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Obtener usuarios de una empresa específica"""
    # Verificar que la empresa existe
    db_company = crud_companies.get_company(db, company_id=company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    users = crud.get_users_by_company(db, company_id=company_id, skip=skip, limit=limit)
    return users
