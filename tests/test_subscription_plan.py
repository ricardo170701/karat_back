import requests
import json

# URL del endpoint
url = "http://localhost:8000/subscription-plans/"

# Datos del plan de suscripción
data = {
    "name": "Plan Premium",
    "plan_type": "PRO",
    "description": "Plan premium con todas las características",
    "price": 99.99,
    "max_users": 100,
    "max_projects": 50,
    "storage_gb": 1000,
    "is_active": True,
    "features": [
        {
            "feature_name": "Gestión de inventario",
            "feature_description": "Control completo de inventario",
            "is_included": True,
            "limit_value": 10000,
        },
        {
            "feature_name": "Reportes avanzados",
            "feature_description": "Reportes detallados y análisis",
            "is_included": True,
        },
    ],
}

# Headers
headers = {"Content-Type": "application/json"}

try:
    # Hacer la petición POST
    response = requests.post(url, json=data, headers=headers)

    print(f"Status Code: {response.status_code}")
    print(f"Response Text: {response.text}")
    try:
        print(f"Response JSON: {response.json()}")
    except:
        print("No se pudo parsear como JSON")

except requests.exceptions.RequestException as e:
    print(f"Error: {e}")
