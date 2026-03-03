from typing import ClassVar
from uuid import UUID
from uuid import uuid4

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

naming_convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "%(table_name)s_%(column_0_N_name)s_key",
    "ck": "ck_%(table_name)s_`%(constraint_name)s`",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class BaseModel(DeclarativeBase):
    metadata: ClassVar[MetaData] = MetaData(naming_convention=naming_convention)

    guid: Mapped[UUID] = mapped_column(primary_key=True, default_factory=uuid4)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} (guid={self.guid})>"
