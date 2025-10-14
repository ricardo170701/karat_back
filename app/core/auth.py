from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from app.core.database import get_db
from app.crud import crud_base as crud
from app import models

# Configurar OAuth2 con el esquema de password bearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Crear un token JWT de acceso

    Args:
        data: Datos a codificar en el token
        expires_delta: Tiempo de expiración opcional

    Returns:
        Token JWT codificado
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_access_token(token: str, credentials_exception):
    """
    Verificar y decodificar un token JWT

    Args:
        token: Token JWT a verificar
        credentials_exception: Excepción a lanzar si falla la verificación

    Returns:
        Username del usuario del token
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")

        if username is None:
            raise credentials_exception

        return username
    except JWTError:
        raise credentials_exception


async def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> models.User:
    """
    Obtener el usuario actual desde el token JWT

    Args:
        token: Token JWT del header Authorization
        db: Sesión de base de datos

    Returns:
        Usuario autenticado

    Raises:
        HTTPException: Si el token es inválido o el usuario no existe
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )

    username = verify_access_token(token, credentials_exception)
    user = crud.get_user_by_username(db, username=username)

    if user is None:
        raise credentials_exception

    return user


async def get_current_active_user(
    current_user: models.User = Depends(get_current_user),
) -> models.User:
    """
    Obtener el usuario actual y verificar que esté activo

    Args:
        current_user: Usuario obtenido del token

    Returns:
        Usuario activo

    Raises:
        HTTPException: Si el usuario está inactivo
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario inactivo"
        )

    return current_user


async def get_current_admin_user(
    current_user: models.User = Depends(get_current_active_user),
) -> models.User:
    """
    Obtener el usuario actual y verificar que sea administrador, owner o superuser

    Args:
        current_user: Usuario activo actual

    Returns:
        Usuario con permisos de admin, owner o superuser

    Raises:
        HTTPException: Si el usuario no tiene permisos suficientes
    """
    if current_user.role not in [
        models.UserRole.SUPERUSER,
        models.UserRole.ADMIN,
        models.UserRole.OWNER,
    ]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos suficientes para realizar esta acción",
        )

    return current_user


async def get_current_owner_user(
    current_user: models.User = Depends(get_current_active_user),
) -> models.User:
    """
    Obtener el usuario actual y verificar que sea owner o superuser

    Args:
        current_user: Usuario activo actual

    Returns:
        Usuario con permisos de owner o superuser

    Raises:
        HTTPException: Si el usuario no es owner ni superuser
    """
    if current_user.role not in [models.UserRole.OWNER, models.UserRole.SUPERUSER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el dueño de la empresa o un superadmin puede realizar esta acción",
        )

    return current_user


async def get_current_superuser(
    current_user: models.User = Depends(get_current_active_user),
) -> models.User:
    """
    Obtener el usuario actual y verificar que sea SUPERUSER

    Args:
        current_user: Usuario activo actual

    Returns:
        Usuario con permisos de SUPERUSER

    Raises:
        HTTPException: Si el usuario no es SUPERUSER
    """
    if current_user.role != models.UserRole.SUPERUSER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción requiere permisos de SUPERADMIN",
        )

    return current_user


def is_superuser(user: models.User) -> bool:
    """
    Verificar si un usuario es SUPERUSER

    Args:
        user: Usuario a verificar

    Returns:
        True si es SUPERUSER, False en caso contrario
    """
    return user.role == models.UserRole.SUPERUSER


def verify_user_company_access(current_user: models.User, company_id: int):
    """
    Verificar que el usuario tenga acceso a una empresa específica

    Args:
        current_user: Usuario autenticado
        company_id: ID de la empresa a verificar

    Raises:
        HTTPException: Si el usuario no pertenece a la empresa
    """
    # Los SUPERUSER tienen acceso a todas las empresas
    if current_user.role == models.UserRole.SUPERUSER:
        return True

    # Otros usuarios solo tienen acceso a su empresa
    if current_user.company_id != company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes acceso a esta empresa",
        )
    return True


def verify_resource_access(
    current_user: models.User, resource_company_id: int, resource_name: str = "recurso"
):
    """
    Verificar que el usuario tenga acceso a un recurso específico de una empresa

    Args:
        current_user: Usuario autenticado
        resource_company_id: ID de la empresa del recurso
        resource_name: Nombre del recurso para el mensaje de error

    Raises:
        HTTPException: Si el usuario no tiene acceso al recurso
    """
    # Los SUPERUSER tienen acceso a todos los recursos
    if current_user.role == models.UserRole.SUPERUSER:
        return True

    # Otros usuarios solo tienen acceso a recursos de su empresa
    if current_user.company_id != resource_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"No tienes acceso a este {resource_name}",
        )
    return True
