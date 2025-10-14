"""
Script para inicializar catálogo de países y tipos de documento
Ejecutar con: python init_countries.py
"""

import sys
import os

# Agregar el directorio raíz al PYTHONPATH para importar app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import SessionLocal
from app.models import Country, DocumentType


def init_countries():
    """Inicializar países y sus tipos de documento"""
    db = SessionLocal()

    try:
        print("Inicializando catalogo de paises y tipos de documento...")
        print("=" * 70)

        countries_data = [
            # Venezuela
            {
                "code": "VE",
                "name": "Venezuela",
                "phone_code": "+58",
                "document_types": [
                    {
                        "code": "V",
                        "name": "Venezolano",
                        "description": "Cédula de Identidad Venezolana",
                        "format_example": "12345678",
                    },
                    {
                        "code": "E",
                        "name": "Extranjero",
                        "description": "Cédula de Identidad para Extranjeros",
                        "format_example": "12345678",
                    },
                    {
                        "code": "J",
                        "name": "Jurídico",
                        "description": "RIF para Personas Jurídicas (Empresas)",
                        "format_example": "405123456",
                    },
                    {
                        "code": "G",
                        "name": "Gobierno",
                        "description": "RIF para Entidades Gubernamentales",
                        "format_example": "200001234",
                    },
                ],
            },
            # Colombia
            {
                "code": "CO",
                "name": "Colombia",
                "phone_code": "+57",
                "document_types": [
                    {
                        "code": "CC",
                        "name": "Cédula de Ciudadanía",
                        "description": "Documento de identidad para ciudadanos colombianos",
                        "format_example": "1234567890",
                    },
                    {
                        "code": "CE",
                        "name": "Cédula de Extranjería",
                        "description": "Documento para extranjeros residentes",
                        "format_example": "123456",
                    },
                    {
                        "code": "TI",
                        "name": "Tarjeta de Identidad",
                        "description": "Para menores de edad",
                        "format_example": "1234567890",
                    },
                    {
                        "code": "NIT",
                        "name": "NIT",
                        "description": "Número de Identificación Tributaria",
                        "format_example": "900123456-1",
                    },
                    {
                        "code": "PP",
                        "name": "Pasaporte",
                        "description": "Pasaporte",
                        "format_example": "AB123456",
                    },
                ],
            },
            # Argentina
            {
                "code": "AR",
                "name": "Argentina",
                "phone_code": "+54",
                "document_types": [
                    {
                        "code": "DNI",
                        "name": "DNI",
                        "description": "Documento Nacional de Identidad",
                        "format_example": "35123456",
                    },
                    {
                        "code": "CUIL",
                        "name": "CUIL",
                        "description": "Código Único de Identificación Laboral",
                        "format_example": "20-35123456-7",
                    },
                    {
                        "code": "CUIT",
                        "name": "CUIT",
                        "description": "Clave Única de Identificación Tributaria",
                        "format_example": "30-12345678-9",
                    },
                ],
            },
            # México
            {
                "code": "MX",
                "name": "México",
                "phone_code": "+52",
                "document_types": [
                    {
                        "code": "RFC",
                        "name": "RFC",
                        "description": "Registro Federal de Contribuyentes",
                        "format_example": "HEOJ850101ABC",
                    },
                    {
                        "code": "CURP",
                        "name": "CURP",
                        "description": "Clave Única de Registro de Población",
                        "format_example": "HEOJ850101HDFRRN09",
                    },
                    {
                        "code": "INE",
                        "name": "INE",
                        "description": "Credencial para Votar",
                        "format_example": "1234567890123",
                    },
                ],
            },
            # Chile
            {
                "code": "CL",
                "name": "Chile",
                "phone_code": "+56",
                "document_types": [
                    {
                        "code": "RUT",
                        "name": "RUT",
                        "description": "Rol Único Tributario",
                        "format_example": "12345678-9",
                    },
                    {
                        "code": "RUN",
                        "name": "RUN",
                        "description": "Rol Único Nacional",
                        "format_example": "12345678-9",
                    },
                ],
            },
            # Perú
            {
                "code": "PE",
                "name": "Perú",
                "phone_code": "+51",
                "document_types": [
                    {
                        "code": "DNI",
                        "name": "DNI",
                        "description": "Documento Nacional de Identidad",
                        "format_example": "12345678",
                    },
                    {
                        "code": "CE",
                        "name": "Carné de Extranjería",
                        "description": "Documento para extranjeros",
                        "format_example": "001234567",
                    },
                    {
                        "code": "RUC",
                        "name": "RUC",
                        "description": "Registro Único de Contribuyentes",
                        "format_example": "20123456789",
                    },
                ],
            },
            # Estados Unidos
            {
                "code": "US",
                "name": "Estados Unidos",
                "phone_code": "+1",
                "document_types": [
                    {
                        "code": "SSN",
                        "name": "Social Security Number",
                        "description": "Número de Seguro Social",
                        "format_example": "123-45-6789",
                    },
                    {
                        "code": "DL",
                        "name": "Driver License",
                        "description": "Licencia de Conducir",
                        "format_example": "D1234567",
                    },
                    {
                        "code": "PP",
                        "name": "Passport",
                        "description": "Pasaporte",
                        "format_example": "123456789",
                    },
                ],
            },
            # España
            {
                "code": "ES",
                "name": "España",
                "phone_code": "+34",
                "document_types": [
                    {
                        "code": "DNI",
                        "name": "DNI",
                        "description": "Documento Nacional de Identidad",
                        "format_example": "12345678A",
                    },
                    {
                        "code": "NIE",
                        "name": "NIE",
                        "description": "Número de Identidad de Extranjero",
                        "format_example": "X1234567A",
                    },
                ],
            },
            # Brasil
            {
                "code": "BR",
                "name": "Brasil",
                "phone_code": "+55",
                "document_types": [
                    {
                        "code": "CPF",
                        "name": "CPF",
                        "description": "Cadastro de Pessoas Físicas",
                        "format_example": "123.456.789-00",
                    },
                    {
                        "code": "CNPJ",
                        "name": "CNPJ",
                        "description": "Cadastro Nacional da Pessoa Jurídica",
                        "format_example": "12.345.678/0001-00",
                    },
                ],
            },
            # Ecuador
            {
                "code": "EC",
                "name": "Ecuador",
                "phone_code": "+593",
                "document_types": [
                    {
                        "code": "CI",
                        "name": "Cédula de Identidad",
                        "description": "Cédula de Ciudadanía Ecuatoriana",
                        "format_example": "1234567890",
                    },
                    {
                        "code": "RUC",
                        "name": "RUC",
                        "description": "Registro Único de Contribuyentes",
                        "format_example": "1234567890001",
                    },
                ],
            },
        ]

        created_countries = 0
        created_doc_types = 0

        for country_data in countries_data:
            # Verificar si el país ya existe
            existing_country = (
                db.query(Country).filter(Country.code == country_data["code"]).first()
            )

            if existing_country:
                print(
                    f"ATENCION: Pais {country_data['name']} ({country_data['code']}) ya existe"
                )
                continue

            # Crear país
            country = Country(
                code=country_data["code"],
                name=country_data["name"],
                phone_code=country_data["phone_code"],
                is_active=True,
            )
            db.add(country)
            db.flush()  # Para obtener el ID
            created_countries += 1

            print(
                f"[OK] Pais creado: {country.name} ({country.code}) {country.phone_code}"
            )

            # Crear tipos de documento
            for doc_type_data in country_data["document_types"]:
                doc_type = DocumentType(
                    country_code=country.code,
                    code=doc_type_data["code"],
                    name=doc_type_data["name"],
                    description=doc_type_data["description"],
                    format_example=doc_type_data["format_example"],
                    is_active=True,
                )
                db.add(doc_type)
                created_doc_types += 1
                print(
                    f"   └─ Tipo: {doc_type.code} - {doc_type.name} (Ej: {doc_type.format_example})"
                )

        db.commit()

        print("=" * 70)
        print(f"\nInicializacion completada!")
        print(f"   [OK] Paises creados: {created_countries}")
        print(f"   [OK] Tipos de documento creados: {created_doc_types}")
        print(f"\nPaises disponibles:")
        print(f"   Venezuela, Colombia, Argentina, Mexico")
        print(f"   Chile, Peru, USA, España, Brasil, Ecuador")
        print("\n" + "=" * 70)

    except Exception as e:
        print(f"\nERROR durante la inicializacion: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_countries()
