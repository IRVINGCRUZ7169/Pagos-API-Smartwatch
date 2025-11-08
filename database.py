from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. URL de conexión a la BD. Usamos SQLite asíncrono (aiosqlite)
DATABASE_URL = "sqlite+aiosqlite:///./pagos.db"

# 2. El "motor" de SQLAlchemy para conectarse
engine = create_async_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# 3. El creador de sesiones (la forma de hablar con la BD)
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine, 
    class_=AsyncSession
)

# 4. Una clase Base de la cual heredarán nuestros modelos de tabla
Base = declarative_base()

# Función para obtener una sesión de BD en los endpoints
async def get_db():
    async with SessionLocal() as session:
        yield session