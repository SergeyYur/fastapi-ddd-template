from dataclasses import dataclass

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from application.common.exceptions.database import CommitError
from application.common.exceptions.database import RollbackError


@dataclass
class SQLAlchemyUnitOfWork:
    async_session: AsyncSession

    async def commit(self) -> None:
        try:
            await self.async_session.commit()
        except SQLAlchemyError as e:
            raise CommitError(context={"original_error": str(e)}) from e

    async def rollback(self) -> None:
        try:
            await self.async_session.rollback()
        except SQLAlchemyError as e:
            raise RollbackError(context={"original_error": str(e)}) from e
