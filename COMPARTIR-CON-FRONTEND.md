# 📦 Archivos para Compartir con el Equipo Frontend

## 📁 Qué Enviarle a tu Colaborador

Comparte estos **2 archivos**:

1. ✅ `docker-compose.frontend.yml`
2. ✅ `README-FRONTEND.md`

---

## 📤 Formas de Compartir

### **Opción 1: Por Email/Slack**

Adjunta los 2 archivos con este mensaje:

```
Hola!

Para correr el backend de Karat en tu máquina:

1. Instala Docker Desktop: https://www.docker.com/products/docker-desktop
2. Guarda los 2 archivos adjuntos en una carpeta
3. Ejecuta en la terminal:
   
   docker-compose -f docker-compose.frontend.yml pull
   docker-compose -f docker-compose.frontend.yml up -d
   
4. Espera 30 segundos e inicializa datos:
   
   docker-compose -f docker-compose.frontend.yml exec api python scripts/init_countries.py
   docker-compose -f docker-compose.frontend.yml exec api python scripts/init_subscription_plans.py

5. Listo! API en http://localhost:8000
   Docs en http://localhost:8000/docs

Cualquier duda, avísame.
```

---

### **Opción 2: Crear Repo para Frontend**

Crea un repo separado `karat-frontend-setup/` con:

```
karat-frontend-setup/
├── docker-compose.yml  (renombrar docker-compose.frontend.yml)
└── README.md  (renombrar README-FRONTEND.md)
```

Tu colaborador:
```bash
git clone https://github.com/tu-usuario/karat-frontend-setup
cd karat-frontend-setup
docker-compose pull
docker-compose up -d
```

---

### **Opción 3: En el mismo repo (carpeta frontend/)**

```
karat_back/
├── frontend-setup/
│   ├── docker-compose.yml
│   └── README.md
```

---

## 🎯 Link Directo a la Imagen

Tu imagen pública en Docker Hub:
```
https://hub.docker.com/r/ricardo170701/karat-api
```

---

## 🔄 Cuando Hagas Cambios en el Backend

### **Tú (Backend):**

```bash
# 1. Build nueva versión
docker build -t ricardo170701/karat-api:latest .

# 2. Push a Docker Hub
docker push ricardo170701/karat-api:latest

# 3. (Opcional) Tag de versión
docker tag ricardo170701/karat-api:latest ricardo170701/karat-api:v0.51
docker push ricardo170701/karat-api:v0.51

# 4. Avisar a tu colaborador: "Nueva versión disponible!"
```

### **Tu Colaborador (Frontend):**

```bash
# 1. Descargar nueva versión
docker-compose -f docker-compose.frontend.yml pull

# 2. Reiniciar con la nueva imagen
docker-compose -f docker-compose.frontend.yml up -d --force-recreate

# ✅ Ya tiene tu última versión
```

---

## 💡 Tips de Comunicación

### **Versionado:**

Usa tags para comunicar cambios:

```bash
# Versión estable
docker push ricardo170701/karat-api:stable

# Versión de desarrollo
docker push ricardo170701/karat-api:dev

# Versión con número
docker push ricardo170701/karat-api:v0.50
```

Tu colaborador puede elegir qué versión usar en `docker-compose.frontend.yml`:

```yaml
api:
  image: ricardo170701/karat-api:stable  # Usa versión estable
  # o
  image: ricardo170701/karat-api:dev     # Usa versión desarrollo
  # o
  image: ricardo170701/karat-api:v0.50   # Usa versión específica
```

---

## 📝 Checklist de Entrega

Antes de compartir, verifica:

- ✅ La imagen está en Docker Hub (https://hub.docker.com/r/ricardo170701/karat-api)
- ✅ La imagen es **pública** (o diste acceso a tu colaborador)
- ✅ Los archivos `docker-compose.frontend.yml` y `README-FRONTEND.md` están listos
- ✅ Probaste que funcione:
  ```bash
  docker-compose -f docker-compose.frontend.yml pull
  docker-compose -f docker-compose.frontend.yml up -d
  ```

---

## 🎉 Ventajas para tu Colaborador

✅ **Setup en 2 minutos** (vs 30 minutos instalando Python, PostgreSQL, etc.)  
✅ **No necesita el código del backend**  
✅ **Siempre tiene la última versión** (con `docker pull`)  
✅ **Entorno idéntico** al tuyo (no más "en mi máquina funciona")  
✅ **Puede enfocarse en el frontend** sin preocuparse del backend  

---

**¡Listo para compartir! 🚀**

