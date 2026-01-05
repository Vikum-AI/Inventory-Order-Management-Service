from datetime import datetime, timezone

from abc import ABC, abstractmethod

from pydantic import BaseModel

from sqlalchemy import select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession


class BaseService(ABC):
    model = None

    def __init__(self, db_session: AsyncSession):
        if self.model is None:
            raise TypeError(
                f"{self.__class__.__name__} is abstract; you must define 'model' in the subclass")
        self.db_session = db_session

    @property
    @abstractmethod
    def model(self):
        pass

    async def get(self, id):
        stmt = select(self.model).where(
            self.model.id == id,
            getattr(self.model, "deleted_at") == None
        )

        result = await self.db_session.execute(stmt)
        obj = result.scalar_one_or_none()

        return obj

    async def list(self):
        stmt = select(self.model).where(
            getattr(self.model, "deleted_at") == None)

        result = await self.db_session.execute(stmt)
        return result.scalars().all()

    async def create(self, obj_in: BaseModel):
        obj = self.model(**obj_in.model_dump())
        self.db_session.add(obj)

        await self.db_session.commit()
        await self.db_session.refresh(obj)

        return obj

    async def update(self, id, obj_in: BaseModel):
        obj = await self.get(id)

        if not obj:
            raise NoResultFound(
                f"{self.model.__name__} with id {id} not found")

        for key, value in obj_in.model_dump().items():
            setattr(obj, key, value)

        await self.db_session.commit()
        await self.db_session.refresh(obj)

        return obj

    async def partial_update(self, id, obj_in: BaseModel):
        obj = await self.get(id)

        if not obj:
            raise NoResultFound(
                f"{self.model.__name__} with id {id} not found")

        for key, value in obj_in.dict(exclude_unset=True).items():
            setattr(obj, key, value)

        await self.db_session.commit()
        await self.db_session.refresh(obj)

        return obj

    async def delete(self, id):
        obj = await self.get(id)

        if not obj:
            raise NoResultFound(
                f"{self.model.__name__} with id {id} not found"
            )

        obj.deleted_at = datetime.now(timezone.utc)
        await self.db_session.commit()
        await self.db_session.refresh(obj)

        return obj
