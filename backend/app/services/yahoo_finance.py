# import yfinance as yf
# import pandas as pd


# def fetch_stock_data(
#     symbol: str,
#     start_date: str = "2016-01-01",
#     end_date: str | None = None
# ) -> pd.DataFrame:

#     symbol = symbol.upper()

#     print(f"Downloading data for {symbol}...")

#     ticker = yf.Ticker(symbol)

#     data = ticker.history(
#         start=start_date,
#         end=end_date,
#         interval="1d",
#         auto_adjust=False
#     )

#     if data.empty:
#         raise ValueError(
#             f"No price data returned by Yahoo Finance for {symbol}"
#         )

#     # Convert index to normal column
#     data = data.reset_index()

#     # Handle possible timezone-aware datetime
#     data["Date"] = pd.to_datetime(data["Date"]).dt.date

#     # Rename Yahoo Finance columns
#     data = data.rename(
#         columns={
#             "Date": "trading_date",
#             "Open": "open_price",
#             "High": "high_price",
#             "Low": "low_price",
#             "Close": "close_price",
#             "Adj Close": "adjusted_close",
#             "Volume": "volume"
#         }
#     )

#     required_columns = [
#         "trading_date",
#         "open_price",
#         "high_price",
#         "low_price",
#         "close_price",
#         "adjusted_close",
#         "volume"
#     ]

#     # Make sure all required columns exist
#     missing_columns = [
#         column
#         for column in required_columns
#         if column not in data.columns
#     ]

#     if missing_columns:
#         raise ValueError(
#             f"Missing columns from Yahoo Finance: {missing_columns}"
#         )

#     data = data[required_columns]

#     # Remove rows without OHLC data
#     data = data.dropna(
#         subset=[
#             "open_price",
#             "high_price",
#             "low_price",
#             "close_price"
#         ]
#     )

#     # Remove duplicate dates
#     data = data.drop_duplicates(
#         subset=["trading_date"]
#     )

#     # Sort chronologically
#     data = data.sort_values(
#         "trading_date"
#     ).reset_index(drop=True)

#     print(
#         f"Downloaded {len(data)} records "
#         f"for {symbol}: "
#         f"{data['trading_date'].iloc[0]} → "
#         f"{data['trading_date'].iloc[-1]}"
#     )

#     return data
#-----------------------------------------------------------------------------
# import yfinance as yf
# import pandas as pd
# from datetime import date, timedelta


# def fetch_stock_data(
#     symbol: str,
#     start_date: str = "2016-01-01",
#     end_date: str | None = None
# ) -> pd.DataFrame:

#     symbol = symbol.upper()

#     print(
#         f"Downloading data for {symbol} "
#         f"from {start_date}..."
#     )

#     ticker = yf.Ticker(symbol)

#     # ------------------------------------------------
#     # Set end date
#     # ------------------------------------------------

#     if end_date is None:

#         # Add one day because Yahoo's end date
#         # is treated as exclusive.
#         end_date = (
#             date.today() + timedelta(days=1)
#         ).isoformat()

#     # ------------------------------------------------
#     # Download
#     # ------------------------------------------------

#     data = ticker.history(
#         start=start_date,
#         end=end_date,
#         interval="1d",
#         auto_adjust=False
#     )

#     if data.empty:

#         print(
#             f"{symbol}: No new data available."
#         )

#         return pd.DataFrame(
#             columns=[
#                 "trading_date",
#                 "open_price",
#                 "high_price",
#                 "low_price",
#                 "close_price",
#                 "adjusted_close",
#                 "volume"
#             ]
#         )

#     # ------------------------------------------------
#     # Reset index
#     # ------------------------------------------------

#     data = data.reset_index()

#     # ------------------------------------------------
#     # Convert date
#     # ------------------------------------------------

#     data["Date"] = pd.to_datetime(
#         data["Date"]
#     ).dt.date

#     # ------------------------------------------------
#     # Rename columns
#     # ------------------------------------------------

#     data = data.rename(
#         columns={
#             "Date": "trading_date",
#             "Open": "open_price",
#             "High": "high_price",
#             "Low": "low_price",
#             "Close": "close_price",
#             "Adj Close": "adjusted_close",
#             "Volume": "volume"
#         }
#     )

#     required_columns = [
#         "trading_date",
#         "open_price",
#         "high_price",
#         "low_price",
#         "close_price",
#         "adjusted_close",
#         "volume"
#     ]

#     missing_columns = [
#         column
#         for column in required_columns
#         if column not in data.columns
#     ]

#     if missing_columns:

#         raise ValueError(
#             f"Missing columns from Yahoo Finance: "
#             f"{missing_columns}"
#         )

#     data = data[required_columns]

#     # ------------------------------------------------
#     # Clean data
#     # ------------------------------------------------

#     data = data.dropna(
#         subset=[
#             "open_price",
#             "high_price",
#             "low_price",
#             "close_price"
#         ]
#     )

#     data = data.drop_duplicates(
#         subset=["trading_date"]
#     )

#     data = data.sort_values(
#         "trading_date"
#     ).reset_index(drop=True)

#     print(
#         f"{symbol}: Downloaded "
#         f"{len(data)} records"
#     )

#     if len(data) > 0:

#         print(
#             f"{symbol}: "
#             f"{data['trading_date'].iloc[0]} "
#             f"→ "
#             f"{data['trading_date'].iloc[-1]}"
#         )

#     return data


import yfinance as yf
import pandas as pd
from datetime import date, timedelta

EMPTY_COLUMNS = [
    "trading_date",
    "open_price",
    "high_price",
    "low_price",
    "close_price",
    "adjusted_close",
    "volume",
]

def fetch_stock_data(
    symbol: str,
    start_date: str = "2016-01-01",
    end_date: str | None = None
) -> pd.DataFrame:

    symbol = symbol.upper()

    # ------------------------------------------------
    # Set end date
    # ------------------------------------------------

    if end_date is None:
        end_date = (
            date.today() + timedelta(days=1)
        ).isoformat()

     # ------------------------------------------------
    # Guard: Skip request if already up to date
    # ------------------------------------------------

    start_dt = date.fromisoformat(str(start_date)[:10])
    end_dt = date.fromisoformat(str(end_date)[:10])

    if start_dt > date.today() or start_dt >= end_dt:
        print(
            f"Yahoo Finance: {symbol} already up to date "
            f"(start={start_date}, end={end_date})."
        )
        return pd.DataFrame(columns=EMPTY_COLUMNS)


    print("\n--------------------------------------")
    print(f"Yahoo Finance: {symbol}")
    print(f"Start date: {start_date}")
    print(f"End date: {end_date}")
    print("--------------------------------------")

    # ------------------------------------------------
    # Download data
    # ------------------------------------------------

    try:
        ticker = yf.Ticker(symbol)

        data = ticker.history(
            start=start_date,
            end=end_date,
            interval="1d",
            auto_adjust=False,
            actions=False,
            raise_errors=True
        )

    except Exception as e:
        print(
            f"ERROR downloading {symbol}: {str(e)}"
        )
        raise RuntimeError(
            f"Yahoo Finance download failed for {symbol}: {e}"
        ) from e

    # ------------------------------------------------
    # Handle empty response
    # ------------------------------------------------

    if data.empty:

        print(
            f"WARNING: Yahoo Finance returned no records "
            f"for {symbol}."
        )

        return pd.DataFrame(
            columns=EMPTY_COLUMNS
        )

    # ------------------------------------------------
    # Reset index
    # ------------------------------------------------

    data = data.reset_index()

    # ------------------------------------------------
    # Identify date column
    # ------------------------------------------------

    date_column = "Date" if "Date" in data.columns else "Datetime"

    if date_column not in data.columns:
        raise ValueError(
            f"Date column missing for {symbol}. "
            f"Received columns: {list(data.columns)}"
        )

    data["trading_date"] = (
        pd.to_datetime(data[date_column])
        .dt.date
    )

    # ------------------------------------------------
    # Rename columns
    # ------------------------------------------------

    data = data.rename(
        columns={
            "Open": "open_price",
            "High": "high_price",
            "Low": "low_price",
            "Close": "close_price",
            "Adj Close": "adjusted_close",
            "Volume": "volume"
        }
    )

    # ------------------------------------------------
    # Handle adjusted close
    # ------------------------------------------------

    if "adjusted_close" not in data.columns:
        data["adjusted_close"] = data["close_price"]

    # ------------------------------------------------
    # Validate required columns
    # ------------------------------------------------

    required_columns = [
        "trading_date",
        "open_price",
        "high_price",
        "low_price",
        "close_price",
        "adjusted_close",
        "volume"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns for {symbol}: {missing_columns}"
        )

    data = data[required_columns].copy()

    # ------------------------------------------------
    # Clean data
    # ------------------------------------------------

    price_columns = [
        "open_price",
        "high_price",
        "low_price",
        "close_price",
        "adjusted_close"
    ]

    for column in price_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    data["volume"] = pd.to_numeric(
        data["volume"],
        errors="coerce"
    )

    data = data.dropna(
        subset=[
            "open_price",
            "high_price",
            "low_price",
            "close_price"
        ]
    )

    data["adjusted_close"] = (
        data["adjusted_close"]
        .fillna(data["close_price"])
    )

    data["volume"] = data["volume"].fillna(0)

    data = data.drop_duplicates(
        subset=["trading_date"],
        keep="last"
    )

    data = data.sort_values(
        "trading_date"
    ).reset_index(drop=True)

    # ------------------------------------------------
    # Final diagnostics
    # ------------------------------------------------

    print(f"Downloaded records: {len(data)}")

    if not data.empty:
        print(
            f"First record: {data['trading_date'].iloc[0]}"
        )
        print(
            f"Last record: {data['trading_date'].iloc[-1]}"
        )

        print(
            f"Requested through: {end_date}"
        )

    print("--------------------------------------\n")

    return data
