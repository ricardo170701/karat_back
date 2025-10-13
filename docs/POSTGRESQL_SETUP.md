# Configuración de PostgreSQL para Karat

## 📋 Pasos para migrar de SQLite a PostgreSQL

### 1. **Instalar PostgreSQL**

#### Windows:

```bash
# Descargar desde: https://www.postgresql.org/download/windows/
# O usar chocolatey:
choco install postgresql
```

#### Linux (Ubuntu/Debian):

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

#### macOS:

```bash
# Usando Homebrew:
brew install postgresql
brew services start postgresql
```

### 2. **Configurar PostgreSQL**

```bash
# Iniciar PostgreSQL
sudo systemctl start postgresql  # Linux
brew services start postgresql   # macOS

# Acceder como superusuario
sudo -u postgres psql

# Crear usuario y base de datos
CREATE USER karat_user WITH PASSWORD 'tu_password_seguro';
CREATE DATABASE karat_db OWNER karat_user;
GRANT ALL PRIVILEGES ON DATABASE karat_db TO karat_user;
\q
```

### 3. **Configurar variables de entorno**

Crea un archivo `.env` en la raíz del proyecto:

```env
# Configuración de Base de Datos PostgreSQL
DATABASE_URL=postgresql://karat_user:tu_password_seguro@localhost:5432/karat_db

# Configuración de la aplicación
SECRET_KEY=tu_clave_secreta_muy_segura_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Configuración del servidor
HOST=0.0.0.0
PORT=8000
```

### 4. **Instalar dependencias**

```bash
pip install -r requirements.txt
```

### 5. **Crear migración inicial**

```bash
# Crear la primera migración
alembic revision --autogenerate -m "Initial migration"

# Aplicar la migración
alembic upgrade head
```

### 6. **Ejecutar la aplicación**

```bash
uvicorn main:app --reload
```

## 🔧 Comandos útiles de Alembic

```bash
# Crear nueva migración
alembic revision --autogenerate -m "Descripción del cambio"

# Aplicar migraciones
alembic upgrade head

# Ver historial de migraciones
alembic history

# Revertir migración
alembic downgrade -1

# Ver estado actual
alembic current
```

## 🚨 Solución de problemas

### Error de conexión:

- Verifica que PostgreSQL esté ejecutándose
- Confirma las credenciales en `.env`
- Asegúrate de que la base de datos existe

### Error de permisos:

```sql
GRANT ALL PRIVILEGES ON DATABASE karat_db TO karat_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO karat_user;
```

### Migrar datos existentes:

Si tienes datos en SQLite que quieres migrar:

1. Exporta datos de SQLite
2. Crea las tablas en PostgreSQL
3. Importa los datos
4. Actualiza las referencias en tu aplicación
