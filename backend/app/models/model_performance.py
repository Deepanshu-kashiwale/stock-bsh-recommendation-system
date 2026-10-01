from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey
)
from sqlalchemy.sql import func

from app.database import Base


class ModelPerformance(Base):

    __tablename__ = "model_performance"

    id = Column(Integer, primary_key=True, index=True)

    stock_id = Column(
        Integer,
        ForeignKey("stocks.id"),
        nullable=False
    )

    model_name = Column(
        String(100),
        nullable=False
    )

    threshold = Column(
        Numeric(5, 4),
        nullable=False
    )

    future_days = Column(
        Integer,
        nullable=False
    )

    train_records = Column(Integer)
    test_records = Column(Integer)

    accuracy = Column(Numeric(10, 6))
    precision_score = Column(Numeric(10, 6))
    recall_score = Column(Numeric(10, 6))
    f1_score = Column(Numeric(10, 6))
    roc_auc = Column(Numeric(10, 6))

    cumulative_return = Column(Numeric(12, 6))
    annualized_return = Column(Numeric(12, 6))
    win_rate = Column(Numeric(10, 6))
    sharpe_ratio = Column(Numeric(10, 6))
    max_drawdown = Column(Numeric(10, 6))
    total_trades = Column(Integer)

    model_path = Column(String(255))

    created_at = Column(
        DateTime,
        server_default=func.now()
    )