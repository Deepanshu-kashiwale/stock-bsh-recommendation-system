import pandas as pd
import numpy as np

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.stock import Stock
from app.models.stock_price import StockPrice
from app.models.indicator import TechnicalIndicator


def calculate_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI).
    """

    delta = series.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    average_gain = gain.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    average_loss = loss.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    rs = average_gain / average_loss

    rsi = 100 - (100 / (1 + rs))

    return rsi


def calculate_atr(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14
) -> pd.Series:
    """
    Calculate Average True Range (ATR).
    """

    previous_close = close.shift(1)

    true_range_1 = high - low
    true_range_2 = (high - previous_close).abs()
    true_range_3 = (low - previous_close).abs()

    true_range = pd.concat(
        [
            true_range_1,
            true_range_2,
            true_range_3
        ],
        axis=1
    ).max(axis=1)

    atr = true_range.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    return atr


def calculate_obv(
    close: pd.Series,
    volume: pd.Series
) -> pd.Series:
    """
    Calculate On-Balance Volume (OBV).
    """

    price_change = close.diff()

    direction = np.where(
        price_change > 0,
        1,
        np.where(
            price_change < 0,
            -1,
            0
        )
    )

    obv = (volume * direction).cumsum()

    return pd.Series(
        obv,
        index=close.index
    )


def calculate_indicators(
    data: pd.DataFrame
) -> pd.DataFrame:
    """
    Calculate all technical indicators required
    by the stock recommendation system.
    """

    data = data.copy()

    # Make sure data is chronological
    data = data.sort_values(
        "trading_date"
    ).reset_index(drop=True)

    close = data["close_price"].astype(float)
    high = data["high_price"].astype(float)
    low = data["low_price"].astype(float)
    volume = data["volume"].astype(float)

    # -------------------------------------------------
    # 1. Simple Moving Average
    # -------------------------------------------------

    data["sma_20"] = close.rolling(
        window=20
    ).mean()

    data["sma_50"] = close.rolling(
        window=50
    ).mean()

    # -------------------------------------------------
    # 2. Exponential Moving Average
    # -------------------------------------------------

    data["ema_20"] = close.ewm(
        span=20,
        adjust=False
    ).mean()

    data["ema_50"] = close.ewm(
        span=50,
        adjust=False
    ).mean()

    # -------------------------------------------------
    # 3. RSI
    # -------------------------------------------------

    data["rsi_14"] = calculate_rsi(
        close,
        period=14
    )

    # -------------------------------------------------
    # 4. MACD
    # -------------------------------------------------

    ema_12 = close.ewm(
        span=12,
        adjust=False
    ).mean()

    ema_26 = close.ewm(
        span=26,
        adjust=False
    ).mean()

    data["macd"] = ema_12 - ema_26

    data["macd_signal"] = data["macd"].ewm(
        span=9,
        adjust=False
    ).mean()

    data["macd_histogram"] = (
        data["macd"]
        - data["macd_signal"]
    )

    # -------------------------------------------------
    # 5. Bollinger Bands
    # -------------------------------------------------

    rolling_mean = close.rolling(
        window=20
    ).mean()

    rolling_std = close.rolling(
        window=20
    ).std()

    data["bollinger_middle"] = rolling_mean

    data["bollinger_upper"] = (
        rolling_mean
        + (2 * rolling_std)
    )

    data["bollinger_lower"] = (
        rolling_mean
        - (2 * rolling_std)
    )

    # -------------------------------------------------
    # 6. ATR
    # -------------------------------------------------

    data["atr_14"] = calculate_atr(
        high,
        low,
        close,
        period=14
    )

    # -------------------------------------------------
    # 7. OBV
    # -------------------------------------------------

    data["obv"] = calculate_obv(
        close,
        volume
    )

    # -------------------------------------------------
    # 8. Daily Return
    # -------------------------------------------------

    data["daily_return"] = close.pct_change()

    # -------------------------------------------------
    # 9. Volatility
    # -------------------------------------------------

    data["volatility"] = (
        data["daily_return"]
        .rolling(window=20)
        .std()
    )

    return data


def generate_indicators_for_stock(
    db: Session,
    symbol: str
):
    """
    Read OHLCV data from PostgreSQL,
    calculate technical indicators,
    and save them to technical_indicators.
    """

    symbol = symbol.upper()

    # -----------------------------------------------
    # Find stock
    # -----------------------------------------------

    stock = db.execute(
        select(Stock).where(
            Stock.symbol == symbol
        )
    ).scalar_one_or_none()

    if stock is None:
        raise ValueError(
            f"Stock {symbol} not found in database"
        )

    # -----------------------------------------------
    # Get historical prices
    # -----------------------------------------------

    prices = db.execute(
        select(StockPrice)
        .where(
            StockPrice.stock_id == stock.id
        )
        .order_by(
            StockPrice.trading_date
        )
    ).scalars().all()

    if not prices:
        raise ValueError(
            f"No price data found for {symbol}"
        )

    # -----------------------------------------------
    # Convert to DataFrame
    # -----------------------------------------------

    data = pd.DataFrame(
        [
            {
                "trading_date": price.trading_date,
                "open_price": float(price.open_price),
                "high_price": float(price.high_price),
                "low_price": float(price.low_price),
                "close_price": float(price.close_price),
                "volume": float(price.volume or 0)
            }
            for price in prices
        ]
    )

    # -----------------------------------------------
    # Calculate indicators
    # -----------------------------------------------

    data = calculate_indicators(data)

    # -----------------------------------------------
    # Save indicators
    # -----------------------------------------------

    inserted = 0
    updated = 0

    for _, row in data.iterrows():

        existing = db.execute(
            select(TechnicalIndicator).where(
                TechnicalIndicator.stock_id == stock.id,
                TechnicalIndicator.trading_date
                == row["trading_date"]
            )
        ).scalar_one_or_none()

        values = {
            "sma_20": row["sma_20"],
            "sma_50": row["sma_50"],
            "ema_20": row["ema_20"],
            "ema_50": row["ema_50"],
            "rsi_14": row["rsi_14"],
            "macd": row["macd"],
            "macd_signal": row["macd_signal"],
            "macd_histogram": row["macd_histogram"],
            "bollinger_upper": row["bollinger_upper"],
            "bollinger_middle": row["bollinger_middle"],
            "bollinger_lower": row["bollinger_lower"],
            "atr_14": row["atr_14"],
            "obv": row["obv"],
            "daily_return": row["daily_return"],
            "volatility": row["volatility"]
        }

        # Convert NaN → None for PostgreSQL
        values = {
            key: (
                None
                if pd.isna(value)
                else float(value)
            )
            for key, value in values.items()
        }

        if existing:

            for key, value in values.items():
                setattr(
                    existing,
                    key,
                    value
                )

            updated += 1

        else:

            indicator = TechnicalIndicator(
                stock_id=stock.id,
                trading_date=row["trading_date"],
                **values
            )

            db.add(indicator)

            inserted += 1

    db.commit()

    return {
        "symbol": symbol,
        "stock_id": stock.id,
        "price_records": len(data),
        "indicators_inserted": inserted,
        "indicators_updated": updated
    }