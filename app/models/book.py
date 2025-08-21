from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.loan import Loan


class Book(Base, TimestampMixin):
    """Book model for library system"""

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    author: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    isbn: Mapped[Optional[str]] = mapped_column(String(20), unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)

    loans: Mapped[List["Loan"]] = relationship(
        "Loan",
        back_populates="book",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Book(id={self.id}, title='{self.title}', author='{self.author}', available={self.is_available})>"

    @property
    def current_loan(self) -> Optional["Loan"]:
        """Get current active loan for this book"""
        for loan in self.loans:
            if loan.is_active:
                return loan
        return None

    @property
    def total_loans_count(self) -> int:
        """Get total number of times this book was borrowed"""
        return len(self.loans)

    @property
    def times_borrowed(self) -> int:
        """Get number of completed loans for this book"""
        return len([loan for loan in self.loans if loan.is_completed])

    def make_available(self) -> None:
        """Mark book as available"""
        self.is_available = True

    def make_unavailable(self) -> None:
        """Mark book as unavailable"""
        self.is_available = False
