#!/usr/bin/env python3
"""
Script para configurar PostgreSQL para el proyecto Karat
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


def create_database():
    """Crear la base de datos PostgreSQL"""

    # Configuración de conexión (sin especificar base de datos)
    db_config = {
        "host": "localhost",
        "port": "5432",
        "user": "usuario",  # Cambia por tu usuario de PostgreSQL
        "password": "password",  # Cambia por tu contraseña
    }

    # Nombre de la base de datos a crear
    db_name = "karat_db"

    try:
        # Conectar a PostgreSQL (sin especificar base de datos)
        conn = psycopg2.connect(**db_config)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

        cursor = conn.cursor()

        # Verificar si la base de datos ya existe
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
        exists = cursor.fetchone()

        if not exists:
            # Crear la base de datos
            cursor.execute(f'CREATE DATABASE "{db_name}"')
            print(f"✅ Base de datos '{db_name}' creada exitosamente")
        else:
            print(f"ℹ️  La base de datos '{db_name}' ya existe")

        cursor.close()
        conn.close()

    except psycopg2.Error as e:
        print(f"❌ Error al crear la base de datos: {e}")
        print("\n📋 Pasos para configurar PostgreSQL:")
        print("1. Instala PostgreSQL en tu sistema")
        print("2. Crea un usuario de base de datos")
        print("3. Actualiza las credenciales en config.py")
        print("4. Ejecuta este script nuevamente")


if __name__ == "__main__":
    print("🚀 Configurando PostgreSQL para Karat...")
    create_database()
