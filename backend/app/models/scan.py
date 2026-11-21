
from datetime import datetime, timezone
from enum import Enum as PyEnum

from sqlalchemy import DateTime, Enum as SQLAlchemyEnum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class ScanStatus(PyEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Scan(Base):
    __tablename__ = "scans"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # CASCADE: automatically deletes all related records in a child table when the matching record is deleted from the parent table
    # 1:m one user many repos scans 
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    repository_url: Mapped[str] = mapped_column(
        String(2048),
        nullable=False,
    )

    status: Mapped[ScanStatus] = mapped_column(
        SQLAlchemyEnum(
            ScanStatus,
            name="scan_status",
            native_enum=True,
            validate_strings=True,
        ),
        default=ScanStatus.PENDING,
        nullable=False,
    )

    findings_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
