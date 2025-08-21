from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.loan import Loan


class User(Base, TimestampMixin):
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)

    loans: Mapped[list['Loan']] = relationship(
        'Loan',
        back_populates='user',
        cascade='all, delete-orphan',
    )

    def __repr__(self) -> str:
        return f'<User(id={self.id}, name={self.name}, email={self.email})>'

    @property
    def active_loans_count(self) -> int:
        """Get count of active loans for this user"""
        return len([loan for loan in self.loans if loan.is_active])

    @property
    def total_loans_count(self) -> int:
        """Get total count of loans for this user"""
        return len(self.loans)
