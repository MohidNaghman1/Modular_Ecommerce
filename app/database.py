from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from config import ASYNC_DATABASE_URL
from typing import AsyncGenerator

Base = declarative_base()

engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True
)


async_session = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)



async def session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as s:
        yield s