from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.config import settings


def create_database_engine():
    """Create database engine based on DATABASE_URL"""

    if settings.is_sqlite:
        # SQLite configuration
        return create_async_engine(
            settings.DATABASE_URL,
            echo=settings.DEBUG,
            future=True,
            poolclass=StaticPool,
            connect_args={
                "check_same_thread": False,
                # SQLite optimizations
                "timeout": 20,
            },
        )
    elif settings.is_postgresql:
        # PostgreSQL configuration
        return create_async_engine(
            settings.DATABASE_URL,
            echo=settings.DEBUG,
            future=True,
            # Connection pool settings
            pool_size=20,
            max_overflow=0,
            pool_pre_ping=True,
            pool_recycle=300,
            # PostgreSQL specific settings
            connect_args={
                "server_settings": {
                    "application_name": "ct-knihovna",
                }
            },
        )
    else:
        raise ValueError(f"Unsupported database type in URL: {settings.DATABASE_URL}")


# Create engine
engine = create_database_engine()

# Create session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get database session.

    Yields:
        AsyncSession: Database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """
    Initialize database tables.

    This should only be used for testing or initial setup.
    For production, use Alembic migrations.
    """
    from app.models import Base

    async with engine.begin() as conn:
        # Drop all tables (use with caution!)
        # await conn.run_sync(Base.metadata.drop_all)

        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
