from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker ,AsyncSession
from dotenv import load_dotenv
import os
from collections.abc import AsyncGenerator
load_dotenv()

DATABASE_URL= os.getenv('DATABASE_URL')
if not DATABASE_URL:
    raise RuntimeError("database_urle not setted")



engine=create_async_engine(
    DATABASE_URL,
    future=True
)

AsyncSessionLocal= async_sessionmaker(engine,expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try: 
            yield session
        finally:
            pass