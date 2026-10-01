import pandas as pd

from sqlalchemy import text
from sqlalchemy.orm import Session


# ---------------------------------------------------------
# LABEL CONFIGURATION
# ---------------------------------------------------------

DEFAULT_THRESHOLD = 0.03       # ±3%
FUTURE_DAYS = 5                # 5 trading days


# ---------------------------------------------------------
# LOAD PRICE + INDICATOR DATA
# ---------------------------------------------------------

def load_ml_data(
    db: Session,
    symbol: str
) -> pd.DataFrame:

    query = text("""
        SELECT
            s.symbol,
            p.trading_date,

            p.open_price,
            p.high_price,
            p.low_price,
            p.close_price,
            p.volume,

            i.sma_20,
            i.sma_50,
            i.ema_20,
            i.ema_50,
            i.rsi_14,

            i.macd,
            i.macd_signal,
            i.macd_histogram,

            i.bollinger_upper,
            i.bollinger_middle,
            i.bollinger_lower,

            i.atr_14,
            i.obv,
            i.daily_return,
            i.volatility

        FROM stocks s

        JOIN stock_prices p
            ON p.stock_id = s.id

        JOIN technical_indicators i
            ON i.stock_id = s.id
            AND i.trading_date = p.trading_date

        WHERE s.symbol = :symbol

        ORDER BY p.trading_date
    """)

    result = db.execute(
        query,
        {"symbol": symbol.upper()}
    )

    rows = result.mappings().all()

    if not rows:
        raise ValueError(
            f"No price/indicator data found for {symbol}"
        )

    return pd.DataFrame(rows)


# ---------------------------------------------------------
# CREATE FUTURE RETURN
# ---------------------------------------------------------

def create_future_return(
    data: pd.DataFrame,
    future_days: int = FUTURE_DAYS
) -> pd.DataFrame:

    data = data.copy()

    data["future_close"] = (
        data["close_price"]
        .shift(-future_days)
    )

    data["future_return"] = (
        (
            data["future_close"]
            - data["close_price"]
        )
        / data["close_price"]
    )

    return data


# ---------------------------------------------------------
# CREATE BUY / HOLD / SELL LABEL
# ---------------------------------------------------------

def create_labels(
    data: pd.DataFrame,
    threshold: float = DEFAULT_THRESHOLD
) -> pd.DataFrame:

    data = data.copy()

    data["recommendation"] = "HOLD"

    data.loc[
        data["future_return"] > threshold,
        "recommendation"
    ] = "BUY"

    data.loc[
        data["future_return"] < -threshold,
        "recommendation"
    ] = "SELL"

    return data


# ---------------------------------------------------------
# PREPARE ML DATASET
# ---------------------------------------------------------

def prepare_ml_dataset(
    db: Session,
    symbol: str,
    threshold: float = DEFAULT_THRESHOLD,
    future_days: int = FUTURE_DAYS
):

    data = load_ml_data(
        db,
        symbol
    )

    data = create_future_return(
        data,
        future_days
    )

    data = create_labels(
        data,
        threshold
    )

    feature_columns = [
        "open_price",
        "high_price",
        "low_price",
        "close_price",
        "volume",

        "sma_20",
        "sma_50",
        "ema_20",
        "ema_50",
        "rsi_14",

        "macd",
        "macd_signal",
        "macd_histogram",

        "bollinger_upper",
        "bollinger_middle",
        "bollinger_lower",

        "atr_14",
        "obv",

        "daily_return",
        "volatility"
    ]

 
    # Remove rows where indicators are not
    # available or future price does not exist.
    data = data.dropna(
        subset=feature_columns + ["future_return"]
    )
    
    # Convert ML features to numeric values
    for column in feature_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    # Remove rows that became invalid during conversion
    data = data.dropna(
        subset=feature_columns + ["future_return"]
    )

    X = data[feature_columns]
    y = data["recommendation"]

    return data, X, y