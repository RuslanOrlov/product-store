from __future__ import annotations

from decimal import Decimal
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.item import Item


class Cart(Base):
    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(primary_key=True)

    items: Mapped[list[Item]] = relationship(
        "Item",
        back_populates="cart",
        uselist=True,
        cascade="all, delete-orphan",
    )

    is_completed: Mapped[bool] = mapped_column(nullable=False)
    discount_amount: Mapped[int] = mapped_column(nullable=False)
    final_total: Mapped[Decimal] = mapped_column(nullable=False)

    # user_id: Mapped[int] = mapped_column(
    #     ForeignKey("users.id"),
    #     nullable=False,
    # )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True,
    )
