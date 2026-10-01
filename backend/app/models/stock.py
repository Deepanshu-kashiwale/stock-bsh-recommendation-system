from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

from app.database import Base


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)

    symbol = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    company_name = Column(
        String(150),
        nullable=False
    )

    sector = Column(
        String(100),
        nullable=True
    )

    exchange = Column(
        String(20),
        default="NSE"
    )

    is_active = Column(
        Boolean,
        default=True
    )

    created_at = Column(
        DateTime,
        server_default=func.current_timestamp()
    )