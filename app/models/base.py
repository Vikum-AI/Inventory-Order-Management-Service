from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy.orm import declared_attr
from sqlalchemy import Column, DateTime, UUID, TIMESTAMP

from app.db.database import Base
from app.utils.generic_helpers import to_snake


class SoftDeleteMixin:
    __abstract__ = True

    deleted_at = Column(TIMESTAMP(timezone=True), nullable=True, index=True)

    def soft_delete(self):
        self.deleted_at = datetime.now(timezone.utc)


class BaseModel(Base):
    __abstract__ = True

    id = Column(UUID(as_uuid=True), primary_key=True,
                default=uuid4, index=True)
    created_at = Column(TIMESTAMP(timezone=True), nullable=False,
                        default=lambda: datetime.now(timezone.utc))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=True,
                        onupdate=lambda: datetime.now(timezone.utc))

    @declared_attr
    def __tablename__(cls):
        return to_snake(cls.__name__)
