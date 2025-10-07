# Karat API

API desarrollada con FastAPI para el proyecto Karat.

## Instalación

1. Crear un entorno virtual:

```bash
python -m venv venv
```

2. Activar el entorno virtual:

```bash
# En Windows
venv\Scripts\activate

# En Linux/Mac
source venv/bin/activate
```

3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

## Ejecución

Para ejecutar el servidor de desarrollo:

```bash
uvicorn main:app --reload
```

La API estará disponible en: http://localhost:8000

## Documentación

- Documentación interactiva (Swagger): http://localhost:8000/docs
- Documentación alternativa (ReDoc): http://localhost:8000/redoc

## Endpoints

- `GET /` - Mensaje de bienvenida
- `GET /health` - Verificación de salud del servicio
- `GET /items/{item_id}` - Ejemplo de endpoint con parámetros
