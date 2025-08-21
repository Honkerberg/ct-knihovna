from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.models.enums.loan_enum import LoanStatus

if TYPE_CHECKING:
    from app.models.book import Book
    from app.models.user import User


class Loan(Base, TimestampMixin):
    """Loan model for tracking book borrowing"""

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Foreign keys
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    # Loan dates
    borrowed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    due_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    returned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Status
    status: Mapped[LoanStatus] = mapped_column(
        String(20),
        default=LoanStatus.ACTIVE,
        nullable=False,
        index=True
    )

    # Relationships
    book: Mapped["Book"] = relationship("Book", back_populates="loans")
    user: Mapped["User"] = relationship("User", back_populates="loans")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.borrowed_at:
            self.borrowed_at = datetime.now(timezone.utc)
        if not self.due_date:
            # Default loan period is 14 days
            self.due_date = self.borrowed_at + timedelta(days=14)

    def __repr__(self) -> str:
        return (
            f"<Loan(id={self.id}, book_id={self.book_id}, user_id={self.user_id}, "
            f"status='{self.status}', due_date='{self.due_date.date()}')>"
        )

    @property
    def is_active(self) -> bool:
        """Check if loan is currently active"""
        return self.status == LoanStatus.ACTIVE and self.returned_at is None

    @property
    def is_completed(self) -> bool:
        """Check if loan is completed (returned)"""
        return self.status == LoanStatus.RETURNED and self.returned_at is not None

    @property
    def is_overdue(self) -> bool:
        """Check if loan is overdue"""
        if self.is_completed:
            return False
        return datetime.now(timezone.utc) > self.due_date

    @property
    def days_overdue(self) -> int:
        """Get number of days overdue (0 if not overdue)"""
        if not self.is_overdue:
            return 0
        return (datetime.now(timezone.utc) - self.due_date).days

    @property
    def days_remaining(self) -> int:
        """Get number of days remaining (negative if overdue)"""
        if self.is_completed:
            return 0
        return (self.due_date - datetime.now(timezone.utc)).days

    def return_book(self) -> None:
        """Mark loan as returned"""
        self.returned_at = datetime.now(timezone.utc)
        self.status = LoanStatus.RETURNED

    def mark_overdue(self) -> None:
        """Mark loan as overdue"""
        if self.is_active and self.is_overdue:
            self.status = LoanStatus.OVERDUE

    def extend_due_date(self, days: int) -> None:
        """Extend due date by specified number of days"""
        if self.is_active:
            self.due_date += timedelta(days=days)
