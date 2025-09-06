# FastAPI Todo Tasks API

Una API REST moderna construida con FastAPI, PostgreSQL, SQLAlchemy y Alembic para gestión de tareas todo con autenticación JWT.

## 🚀 Características

- ✅ API REST completa para gestión de tareas todo
- 🔐 Autenticación y autorización JWT
- 👥 Sistema de usuarios con roles
- 📊 Base de datos PostgreSQL con SQLAlchemy ORM
- 🔄 Migraciones con Alembic
- 🐳 Dockerización completa
- 📖 Documentación automática con Swagger/OpenAPI
- 🔒 Middlewares de seguridad y logging
- ✨ Paginación y filtrado de datos

## 🛠️ Tecnologías

- **FastAPI** - Framework web moderno y de alto rendimiento
- **PostgreSQL** - Base de datos relacional
- **SQLAlchemy** - ORM de Python
- **Alembic** - Herramienta de migración de BD
- **Pydantic** - Validación de datos
- **JWT** - Autenticación basada en tokens
- **Docker & Docker Compose** - Contenedores
- **Uvicorn** - Servidor ASGI

## 📋 Prerrequisitos

- Docker y Docker Compose instalados
- Git
- Python 3.12+ (opcional, para desarrollo local)

## 🔧 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/fastapi_pg_sqlalchemy_alembic.git
cd fastapi_pg_sqlalchemy_alembic
```

### 2. Configurar variables de entorno

Copia el archivo de ejemplo y genera una clave secreta segura:

```bash
cp .env.example .env
```

### 3. Generar clave secreta JWT

Genera una clave secreta segura para JWT:

```bash
# Opción 1: Usando openssl
openssl rand -hex 32

# Opción 2: Usando Python
python -c "import secrets; print(secrets.token_hex(32))"
```

Edita el archivo `.env` y reemplaza `your-super-secret-jwt-key-change-in-production` con la clave generada:

```bash
# Editar manualmente el archivo .env o usar sed
sed -i "s/your-super-secret-jwt-key-change-in-production/$(openssl rand -hex 32)/g" .env
```

### 4. Levantar la aplicación con Docker

```bash
# Construir y levantar todos los servicios
docker-compose up --build

# O en modo detached (segundo plano)
docker-compose up -d --build
```

### 5. Verificar que la aplicación esté funcionando

Una vez levantados los contenedores, puedes acceder a:

- **API**: http://localhost:8000
- **Documentación Swagger**: http://localhost:8000/docs
- **Documentación ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health-check
- **Base de datos PostgreSQL**: localhost:5433

## 📖 Uso de la API

### Credenciales por defecto

La aplicación crea automáticamente un usuario administrador:

- **Username**: admin
- **Password**: admin
- **Email**: admin@admin.com

### Endpoints principales

- `POST /accounts/signin` - Autenticar usuario
- `POST /accounts/signout` - Desautenticar usuario
  
- `GET /users` - Listar usuarios
- `GET /users/{user_id}` - Obtener usuario 
- `POST /users` - Crear usuario
- `PUT /users/{user_id}` - Actualizar usuario 
- `DELETE /users/{user_id}` - Eliminar usuario 
  
- `GET /tasks` - Listar tareas
- `GET /tasks/{task_id}` - Obtener tareas
- `POST /tasks` - Crear nueva tarea
- `PUT /tasks/{task_id}` - Actualizar tarea
- `DELETE /tasks/{task_id}` - Eliminar tarea

### Ejemplo de uso con curl

```bash
# 1. Login
curl -X POST "http://localhost:8000/accounts/signin" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=admin&password=admin"

# 2. Crear una tarea (reemplaza {token} con el token obtenido)
curl -X POST "http://localhost:8000/tasks" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer {token}" \
     -d '{"title":"Mi primera tarea","description":"Descripción de la tarea"}'

# 3. Listar tareas
curl -X GET "http://localhost:8000/tasks" \
     -H "Authorization: Bearer {token}"
```

## 🔨 Desarrollo local

### Instalación sin Docker

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar base de datos PostgreSQL local
# (asegúrate de tener PostgreSQL ejecutándose)

# Ejecutar migraciones
alembic upgrade head

# Ejecutar servidor de desarrollo
uvicorn src.server:app --reload --host 0.0.0.0 --port 8000
```

### Comandos útiles de desarrollo

```bash
# Ver logs de la aplicación
docker-compose logs -f api

# Ejecutar migraciones manualmente
docker-compose exec api alembic upgrade head

# Acceder al contenedor de la API
docker-compose exec api bash

# Acceder a PostgreSQL
docker-compose exec db psql -U postgres -d postgres

# Detener servicios
docker-compose down

# Detener servicios y eliminar volúmenes
docker-compose down -v
```

## 📁 Estructura del proyecto

```
.
├── src/
│   ├── auth/           # Módulo de autenticación
│   ├── users/          # Módulo de usuarios
│   ├── todo_tasks/     # Módulo de tareas todo
│   ├── cmd/            # Comandos y scripts
│   ├── middlewares/    # Middlewares del proyecto
│   ├── database.py     # Configuración de BD
│   ├── settings.py     # Configuración de la app
│   ├── pagination.py   # Configuración para paginacion
│   └── server.py       # Aplicación principal
│   └── test_server.py  # Test de la aplicación
├── alembic/            # Migraciones de BD
├── docker-compose.yml  # Orquestación de contenedores
├── Dockerfile          # Imagen de la aplicación
├── requirements.txt    # Dependencias de Python
├── .env.example        # Variables de entorno de ejemplo
└── README.md          # Este archivo
```

## 🧪 Tests

```bash
# Ejecutar tests
docker-compose exec api pytest

# Con cobertura
docker-compose exec api pytest --cov=src
```

## 🐛 Solución de problemas

### La aplicación no inicia
1. Verifica que los puertos 8000 y 5433 estén libres
2. Comprueba que Docker y Docker Compose estén instalados correctamente
3. Revisa los logs: `docker-compose logs`

### Error de conexión a la base de datos
1. Verifica que el servicio de PostgreSQL esté funcionando: `docker-compose ps`
2. Comprueba las variables de entorno en el archivo `.env`
3. Espera unos segundos más para que la BD esté completamente inicializada

### Problema con migraciones
```bash
# Resetear migraciones (¡CUIDADO: elimina todos los datos!)
docker-compose down -v
docker-compose up --build
```

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request