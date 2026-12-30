import importlib
from datetime import UTC, datetime

from sqlalchemy import DateTime, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from src.settings import settings

DATABASE_URL = settings.DATABASE_URL

MODEL_MODULES = (
    "src.features.auth.user_model",
    "src.features.chat.message_model",
    "src.features.files.file_model",
)


class Base(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )


engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=1800)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def register_models():
    for module in MODEL_MODULES:
        importlib.import_module(module)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
