from collections.abc import AsyncGenerator

from dishka import Provider
from dishka import Scope
from dishka import provide
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine

from infrastructure.config import Settings
from infrastructure.database.unit_of_work import SQLAlchemyUnitOfWork


class DatabaseProvider(Provider):

    @provide(scope=Scope.APP)
    def get_async_engine(self, settings: Settings) -> AsyncEngine:
        return create_async_engine(
            url=settings.database.url.encoded_string(),
            pool_size=settings.database.pool_size,
            max_overflow=settings.database.max_overflow,
            pool_timeout=settings.database.pool_timeout,
        )

    @provide(scope=Scope.APP)
    async def get_async_session_factory(self, async_engine: AsyncEngine) -> async_sessionmaker:
        return async_sessionmaker(bind=async_engine, class_=AsyncSession, expire_on_commit=False)

    @provide(scope=Scope.REQUEST)
    async def get_async_session(self, async_session_factory: async_sessionmaker) -> AsyncGenerator[AsyncSession]:
        async with async_session_factory() as async_session:
            yield async_session

    @provide(scope=Scope.REQUEST)
    async def get_sqlalchemy_unit_of_work(self, async_session: AsyncSession) -> SQLAlchemyUnitOfWork:
        return SQLAlchemyUnitOfWork(async_session=async_session)
