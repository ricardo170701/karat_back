"""
Script para inicializar clientes demo
Ejecutar con: python scripts/init_demo_customers.py

Crea 20 clientes de prueba con:
- Diferentes paises (Venezuela, Colombia, Argentina, Mexico, etc.)
- Diferentes tipos de documentos
- Distribuidos globalmente
"""

import sys
import os

# Agregar el directorio raiz al PYTHONPATH para importar app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import SessionLocal
from app.models import Customer, Country


def init_demo_customers():
    """Crear clientes demo variados"""
    db = SessionLocal()

    try:
        print("")
        print("=" * 70)
        print("INICIALIZANDO CLIENTES DEMO")
        print("=" * 70)
        print("")

        # Verificar que existan países
        countries_count = db.query(Country).count()
        if countries_count == 0:
            print("ERROR: No se encontraron paises en la base de datos.")
            print("Ejecuta primero: python scripts/init_countries.py")
            return

        # Definir los clientes demo (20 clientes)
        customers_data = [
            # Clientes Venezolanos (10)
            {"name": "Carlos Rodriguez", "email": "carlos.rodriguez@email.com", "phone": "+58414-1234567", "address": "Av. Libertador, Caracas", "country_code": "VE", "document_type_code": "V", "document_number": "12345678", "notes": "Cliente frecuente VIP"},
            {"name": "Maria Gonzalez", "email": "maria.gonzalez@email.com", "phone": "+58424-9876543", "address": "Calle Real, Valencia", "country_code": "VE", "document_type_code": "V", "document_number": "23456789", "notes": None},
            {"name": "Jose Martinez", "email": "jose.martinez@email.com", "phone": "+58412-5551234", "address": "Av. Bolivar, Maracaibo", "country_code": "VE", "document_type_code": "V", "document_number": "34567890", "notes": "Compras mensuales grandes"},
            {"name": "Ana Perez", "email": "ana.perez@email.com", "phone": "+58426-7778888", "address": "Centro, Barquisimeto", "country_code": "VE", "document_type_code": "V", "document_number": "45678901", "notes": None},
            {"name": "Luis Hernandez", "email": "luis.hernandez@email.com", "phone": "+58414-3334444", "address": "Los Palos Grandes, Caracas", "country_code": "VE", "document_type_code": "V", "document_number": "56789012", "notes": "Cliente VIP - Descuento especial 10%"},
            {"name": "Daniela Mendez", "email": "daniela.mendez@email.com", "phone": "+58412-1112222", "address": "Las Mercedes, Caracas", "country_code": "VE", "document_type_code": "V", "document_number": "67890123", "notes": None},
            {"name": "Miguel Rivas", "email": "miguel.rivas@email.com", "phone": "+58424-3334444", "address": "El Viñedo, Valencia", "country_code": "VE", "document_type_code": "V", "document_number": "78901234", "notes": "Descuento corporativo 15%"},
            {"name": "Gabriela Suarez", "email": "gabriela.suarez@email.com", "phone": "+58426-5556666", "address": "Bella Vista, Maracaibo", "country_code": "VE", "document_type_code": "V", "document_number": "89012345", "notes": None},
            {"name": "Andres Navarro", "email": "andres.navarro@email.com", "phone": "+58414-7778889", "address": "La California, Caracas", "country_code": "VE", "document_type_code": "V", "document_number": "90123456", "notes": "Cliente VIP desde 2020"},
            {"name": "Carmen Villegas", "email": "carmen.villegas@email.com", "phone": "+58424-1122334", "address": "San Bernardino, Caracas", "country_code": "VE", "document_type_code": "V", "document_number": "11223344", "notes": None},
            # Clientes Colombianos (3)
            {"name": "Sofia Torres", "email": "sofia.torres@email.com", "phone": "+57-310-1234567", "address": "Carrera 7, Bogota", "country_code": "CO", "document_type_code": "CC", "document_number": "1234567890", "notes": None},
            {"name": "Diego Ramirez", "email": "diego.ramirez@email.com", "phone": "+57-320-9876543", "address": "Poblado, Medellin", "country_code": "CO", "document_type_code": "CC", "document_number": "2345678901", "notes": "Cliente corporativo"},
            {"name": "Valentina Lopez", "email": "valentina.lopez@email.com", "phone": "+57-315-5551234", "address": "Norte, Cali", "country_code": "CO", "document_type_code": "CC", "document_number": "3456789012", "notes": None},
            # Clientes Argentinos (3)
            {"name": "Santiago Fernandez", "email": "santiago.fernandez@email.com", "phone": "+54-11-12345678", "address": "Palermo, Buenos Aires", "country_code": "AR", "document_type_code": "DNI", "document_number": "35123456", "notes": "Preferencia por pagos en efectivo"},
            {"name": "Camila Garcia", "email": "camila.garcia@email.com", "phone": "+54-11-98765432", "address": "Recoleta, Buenos Aires", "country_code": "AR", "document_type_code": "DNI", "document_number": "36234567", "notes": None},
            {"name": "Mateo Ruiz", "email": "mateo.ruiz@email.com", "phone": "+54-11-55512345", "address": "Centro, Cordoba", "country_code": "AR", "document_type_code": "DNI", "document_number": "37345678", "notes": None},
            # Clientes Mexicanos (2)
            {"name": "Isabella Morales", "email": "isabella.morales@email.com", "phone": "+52-55-12345678", "address": "Roma Norte, CDMX", "country_code": "MX", "document_type_code": "CURP", "document_number": "MORI850101MDFRRN09", "notes": "Cliente VIP - Compras frecuentes"},
            {"name": "Sebastian Jimenez", "email": "sebastian.jimenez@email.com", "phone": "+52-55-98765432", "address": "Polanco, CDMX", "country_code": "MX", "document_type_code": "CURP", "document_number": "JIMS900215HDFRMB08", "notes": None},
            # Clientes Chilenos (2)
            {"name": "Emilia Silva", "email": "emilia.silva@email.com", "phone": "+56-9-12345678", "address": "Providencia, Santiago", "country_code": "CL", "document_type_code": "RUT", "document_number": "12345678-9", "notes": None},
            {"name": "Benjamin Vargas", "email": "benjamin.vargas@email.com", "phone": "+56-9-98765432", "address": "Las Condes, Santiago", "country_code": "CL", "document_type_code": "RUT", "document_number": "23456789-0", "notes": "Cliente corporativo - Factura mensual"},
        ]

        created_count = 0
        existing_count = 0

        for customer_data in customers_data:
            # Verificar si el cliente ya existe
            existing = db.query(Customer).filter(
                Customer.email == customer_data["email"]
            ).first()

            if existing:
                print(f"ATENCION: Cliente '{customer_data['name']}' ya existe")
                existing_count += 1
                continue

            # Crear el cliente
            customer = Customer(**customer_data)
            db.add(customer)
            db.flush()
            
            created_count += 1
            
            # Obtener país para mostrar
            country = db.query(Country).filter(
                Country.code == customer_data["country_code"]
            ).first()
            
            print(f"[OK] Cliente creado: {customer.name}")
            print(f"     Pais: {country.name if country else 'N/A'}")
            print(f"     Doc: {customer.document_type_code}-{customer.document_number}")
            print(f"     Email: {customer.email}")
            print(f"     ID: {customer.id}")
            print("")

        db.commit()

        print("=" * 70)
        print("Inicializacion completada!")
        print(f"   [OK] Clientes creados: {created_count}")
        print(f"   [INFO] Clientes existentes: {existing_count}")
        print("")
        
        # Mostrar estadísticas
        total_customers = db.query(Customer).count()
        
        print("Estadisticas:")
        print(f"   Total clientes en BD: {total_customers}")
        print("")
        
        # Estadísticas por país
        print("Clientes por Pais:")
        countries = db.query(Country).all()
        for country in countries:
            count = db.query(Customer).filter(
                Customer.country_code == country.code
            ).count()
            if count > 0:
                print(f"   {country.name}: {count} clientes")
        
        print("")
        print("=" * 70)
        print("")
        print("Puedes ver estos clientes en:")
        print("   GET http://localhost:8000/customers/")
        print("")
        print("O en Swagger UI:")
        print("   http://localhost:8000/docs")
        print("")

    except Exception as e:
        print(f"\nERROR durante la inicializacion: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_demo_customers()

