from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .auth.router import router as auth_router
from .users.router import router as user_router
from .todo_tasks.router import router as todo_task_router
from .cmd.init_superuser import init_superuser
from .settings import settings
from .middlewares import AccessLoggerHTTPMiddleware
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_superuser()
    except Exception as e:
        print(f"Error al inicializar el superusuario: {e}")
    finally:
        yield
        
origins = [
    "*", # Allows all origins. Only for development purposes!
]

app = FastAPI(
    title="Todo Tasks API", 
    version="0.0.1",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(AccessLoggerHTTPMiddleware)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(todo_task_router)

@app.get("/health-check")
async def health_check():
    return {"status": "UP", "settings": settings.model_dump()}
