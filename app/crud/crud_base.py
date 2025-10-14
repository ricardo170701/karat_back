from sqlalchemy.orm import Session
from app.models import User
from app.schemas import UserCreate, UserUpdate
from typing import List, Optional
from passlib.context import CryptContext

# Configurar el contexto de hash de contraseñas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verificar una contraseña"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Generar hash de una contraseña"""
    return pwd_context.hash(password)


def get_user(db: Session, user_id: int) -> Optional[User]:
    """Obtener un usuario por su ID"""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Obtener un usuario por su username"""
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Obtener un usuario por su email"""
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """Obtener lista de usuarios con paginación"""
    return db.query(User).offset(skip).limit(limit).all()


def get_users_by_company(
    db: Session, company_id: int, skip: int = 0, limit: int = 100
) -> List[User]:
    """Obtener usuarios de una empresa específica"""
    return (
        db.query(User)
        .filter(User.company_id == company_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_user(db: Session, user: UserCreate) -> User:
    """Crear un nuevo usuario"""
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        nombre=user.nombre,
        apellido=user.apellido,
        hashed_password=hashed_password,
        is_active=user.is_active,
        company_id=user.company_id,
        role=user.role,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Autenticar un usuario"""
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
    """Actualizar un usuario existente"""
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user:
        update_data = user_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)
        db.commit()
        db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """Eliminar un usuario"""
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
        return True
    return False
