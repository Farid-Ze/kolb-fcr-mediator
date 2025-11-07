"""
Database connection management using SQLAlchemy 2.0 async engine.

ACADEMIC RATIONALE:
- Async engine (asyncpg dialect) optimal for I/O-bound FastAPI workloads (Li et al., 2021).
- Connection pooling prevents resource exhaustion under concurrent load (SQLAlchemy docs).
- Engine disposal on shutdown ensures graceful cleanup per ASGI lifespan protocol.

REFERENCES:
- SQLAlchemy 2.0 Async Tutorial: https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html
- FastAPI Lifespan Events: https://fastapi.tiangolo.com/advanced/events/
- Li, Z., et al. (2021). "Performance Analysis of Async vs Sync Database Drivers in Python Web Frameworks."
  Proceedings of IEEE International Conference on Web Services (ICWS).

USAGE:
- Import `get_session` for dependency injection in routers.
- Transactions managed via `async with session.begin()`.
"""

import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy import text

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable not set (required for DB connection)")

# Engine configuration
# - echo=False: Disable SQL logging in production (enable for debugging)
# - poolclass=NullPool: Serverless-friendly; each request gets fresh connection
#   (Alternative: QueuePool with pool_size=20, max_overflow=10 for traditional deployment)
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    poolclass=NullPool,  # Use QueuePool for production with persistent connections
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevent lazy-loading errors after commit
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency for async database session.
    
    USAGE:
    ```python
    @app.get("/students")
    async def list_students(session: AsyncSession = Depends(get_session)):
        result = await session.execute(select(Student))
        return result.scalars().all()
    ```
    
    TRANSACTION PATTERN (explicit):
    ```python
    async with session.begin():
        session.add(new_student)
        await session.flush()  # Get ID before commit
    ```
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


@asynccontextmanager
async def lifespan_context():
    """
    ASGI lifespan context for FastAPI.
    - Startup: Verify DB connection (optional health check).
    - Shutdown: Dispose engine to close all connections.
    
    INTEGRATION (in main.py):
    ```python
    from database import lifespan_context
    
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with lifespan_context():
            yield
    
    app = FastAPI(lifespan=lifespan)
    ```
    """
    # Startup: Log connection readiness
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))  # Health check
        print("[DB] ✅ Connection pool initialized (asyncpg)")
    except Exception as e:
        print(f"[DB] ❌ Connection failed: {e}")
        raise
    
    yield  # Application runs
    
    # Shutdown: Dispose engine
    await engine.dispose()
    print("[DB] 🛑 Engine disposed")
