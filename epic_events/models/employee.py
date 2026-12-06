"""Define the SQLAlchemy ORM model for employee."""

from typing import TYPE_CHECKING

from sqlalchemy import (
    BINARY,
    Boolean,
    ForeignKey,
    Integer,
    String,
    text,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
    validates,
)

from epic_events.database import Base
from epic_events.models.encrypted_types import EncryptedString
from epic_events.security.encryption import compute_email_index

if TYPE_CHECKING:
    from epic_events.models.customer import Customer
    from epic_events.models.event import Event
    from epic_events.models.role import Role


class Employee(Base):
    """Represent an employee in the database."""

    __tablename__ = "employee"

    id_employee: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    full_name: Mapped[str] = mapped_column(
        EncryptedString(),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        EncryptedString(),
        nullable=False,
    )

    email_index: Mapped[bytes] = mapped_column(
        BINARY(32),
        nullable=False,
        unique=True,
    )

    password_hash: Mapped[str] = mapped_column(
        String(250),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1"),
    )

    id_role: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "role.id_role",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    role: Mapped["Role"] = relationship(
        back_populates="employees",
    )

    customers: Mapped[list["Customer"]] = relationship(
        back_populates="sales_employee",
    )

    events: Mapped[list["Event"]] = relationship(
        back_populates="support_employee",
    )

    @validates("email")
    def update_email_index(self, _key: str, email: str) -> str:
        """Synchronize the blind index when the email changes."""
        self.email_index = compute_email_index(email)
        return email

    def __repr__(self) -> str:
        return (
            f"Employee(id_employee={self.id_employee}, "
            f"full_name={self.full_name!r})"
        )
