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


class TechnicalIndicator(Base):

    __tablename__ = "technical_indicators"

    id = Column(BigInteger, primary_key=True, index=True)

    stock_id = Column(
        Integer,
        ForeignKey("stocks.id", ondelete="CASCADE"),
        nullable=False
    )

    trading_date = Column(
        Date,
        nullable=False
    )

    sma_20 = Column(Numeric(15, 6))
    sma_50 = Column(Numeric(15, 6))

    ema_20 = Column(Numeric(15, 6))
    ema_50 = Column(Numeric(15, 6))

    rsi_14 = Column(Numeric(10, 6))

    macd = Column(Numeric(15, 6))
    macd_signal = Column(Numeric(15, 6))
    macd_histogram = Column(Numeric(15, 6))

    bollinger_upper = Column(Numeric(15, 6))
    bollinger_middle = Column(Numeric(15, 6))
    bollinger_lower = Column(Numeric(15, 6))

    atr_14 = Column(Numeric(15, 6))

    obv = Column(Numeric(20, 4))

    daily_return = Column(Numeric(12, 6))
    volatility = Column(Numeric(12, 6))

    created_at = Column(
        DateTime,
        server_default=func.current_timestamp()
    )

    __table_args__ = (
        UniqueConstraint(
            "stock_id",
            "trading_date",
            name="uq_indicator_stock_date"
        ),
    )