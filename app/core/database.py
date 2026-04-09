from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Fallback/validation logic for DB Connection
try:
    engine = create_async_engine(
        settings.SQLALCHEMY_DATABASE_URI,
        pool_pre_ping=True, # Validates connection before usage
        echo=False
    )
    SessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine, class_=AsyncSession
    )
    Base = declarative_base()
except Exception as e:
    logger.error(f"Database connection setup failed: {e}")
    raise RuntimeError("Failed to initialize database engine. Ensure PostgreSQL is running.")

async def get_db():
    """ Dependency to generate a database session per request """
    async with SessionLocal() as db:
        try:
            yield db
        finally:
            await db.close()

async def init_db():
    """ Create all tables in database """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
