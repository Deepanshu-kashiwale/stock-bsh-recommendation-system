from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    Date,
    Numeric,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.sql import func

from app.database import Base


class StockPrice(Base):
    __tablename__ = "stock_prices"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True
    )

    stock_id = Column(
        Integer,
        ForeignKey("stocks.id", ondelete="CASCADE"),
        nullable=False
    )

    trading_date = Column(
        Date,
        nullable=False
    )

    open_price = Column(
        Numeric(15, 4)
    )

    high_price = Column(
        Numeric(15, 4)
    )

    low_price = Column(
        Numeric(15, 4)
    )

    close_price = Column(
        Numeric(15, 4)
    )

    adjusted_close = Column(
        Numeric(15, 4)
    )

    volume = Column(
        BigInteger
    )

    created_at = Column(
        DateTime,
        server_default=func.current_timestamp()
    )

    __table_args__ = (
        UniqueConstraint(
            "stock_id",
            "trading_date",
            name="uq_stock_price_date"
        ),
    )