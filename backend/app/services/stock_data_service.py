# from sqlalchemy.orm import Session
# from sqlalchemy import select

# from app.models.stock import Stock
# from app.models.stock_price import StockPrice
# from app.services.yahoo_finance import fetch_stock_data


# def insert_stock_data(
#     db: Session,
#     symbol: str,
#     company_name: str,
#     sector: str = None
# ):

#     symbol = symbol.upper()

#     # --------------------------------------------------
#     # 1. Find stock in database
#     # --------------------------------------------------

#     stock = db.execute(
#         select(Stock).where(
#             Stock.symbol == symbol
#         )
#     ).scalar_one_or_none()

#     # --------------------------------------------------
#     # 2. Create stock if it doesn't exist
#     # --------------------------------------------------

#     if stock is None:

#         stock = Stock(
#             symbol=symbol,
#             company_name=company_name,
#             sector=sector,
#             exchange="NSE",
#             is_active=True
#         )

#         db.add(stock)
#         db.commit()
#         db.refresh(stock)

#     # --------------------------------------------------
#     # 3. Download Yahoo Finance data
#     # --------------------------------------------------

#     data = fetch_stock_data(
#         symbol=symbol,
#         start_date="2016-01-01"
#     )

#     inserted = 0
#     skipped = 0

#     # --------------------------------------------------
#     # 4. Insert each trading day
#     # --------------------------------------------------

#     for _, row in data.iterrows():

#         existing = db.execute(
#             select(StockPrice).where(
#                 StockPrice.stock_id == stock.id,
#                 StockPrice.trading_date == row["trading_date"]
#             )
#         ).scalar_one_or_none()

#         if existing:

#             skipped += 1
#             continue

#         price = StockPrice(
#             stock_id=stock.id,
#             trading_date=row["trading_date"],
#             open_price=row["open_price"],
#             high_price=row["high_price"],
#             low_price=row["low_price"],
#             close_price=row["close_price"],
#             adjusted_close=row["adjusted_close"],
#             volume=row["volume"]
#         )

#         db.add(price)

#         inserted += 1

#     db.commit()

#     return {
#         "symbol": symbol,
#         "stock_id": stock.id,
#         "downloaded_records": len(data),
#         "inserted_records": inserted,
#         "skipped_records": skipped
#     }

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.models.stock import Stock
from app.models.stock_price import StockPrice
from app.services.yahoo_finance import fetch_stock_data


def get_or_create_stock(
    db: Session,
    symbol: str,
    company_name: str,
    sector: str = None
):
    """
    Find an existing stock or create it.
    """

    symbol = symbol.upper()

    stock = db.execute(
        select(Stock).where(
            Stock.symbol == symbol
        )
    ).scalar_one_or_none()

    if stock:
        return stock

    stock = Stock(
        symbol=symbol,
        company_name=company_name,
        sector=sector,
        exchange="NSE",
        is_active=True
    )

    db.add(stock)
    db.commit()
    db.refresh(stock)

    return stock


def get_latest_price_date(
    db: Session,
    stock_id: int
):
    """
    Get the latest trading date already stored
    for a stock.
    """

    latest_date = db.execute(
        select(StockPrice.trading_date)
        .where(
            StockPrice.stock_id == stock_id
        )
        .order_by(
            StockPrice.trading_date.desc()
        )
        .limit(1)
    ).scalar_one_or_none()

    return latest_date


def insert_stock_data(
    db: Session,
    symbol: str,
    company_name: str,
    sector: str = None
):
    """
    Import stock price data.

    First run:
        Downloads complete history from 2016.

    Subsequent runs:
        Downloads only data after the latest
        date already stored in PostgreSQL.
    """

    symbol = symbol.upper()

    # ------------------------------------------------
    # 1. Get/create stock
    # ------------------------------------------------

    stock = get_or_create_stock(
        db=db,
        symbol=symbol,
        company_name=company_name,
        sector=sector
    )

    # ------------------------------------------------
    # 2. Find latest stored date
    # ------------------------------------------------

    latest_date = get_latest_price_date(
        db=db,
        stock_id=stock.id
    )

    if latest_date:

        # Start one day after the latest stored date
        from datetime import timedelta

        start_date = (
            latest_date + timedelta(days=1)
        ).isoformat()

        print(
            f"{symbol}: Existing data until "
            f"{latest_date}"
        )

        print(
            f"{symbol}: Fetching data from "
            f"{start_date}"
        )

    else:

        start_date = "2016-01-01"

        print(
            f"{symbol}: No existing price data."
        )

        print(
            f"{symbol}: Fetching complete history "
            f"from {start_date}"
        )

    # ------------------------------------------------
    # 3. Download data
    # ------------------------------------------------

    data = fetch_stock_data(
        symbol=symbol,
        start_date=start_date
    )

    # ------------------------------------------------
    # 4. Nothing new
    # ------------------------------------------------

    if data.empty:

        return {
            "symbol": symbol,
            "stock_id": stock.id,
            "downloaded_records": 0,
            "inserted_records": 0,
            "updated_records": 0,
            "message": "Already up to date"
        }

    # ------------------------------------------------
    # 5. Convert DataFrame to records
    # ------------------------------------------------

    records = []

    for _, row in data.iterrows():

        records.append({
            "stock_id": stock.id,
            "trading_date": row["trading_date"],
            "open_price": row["open_price"],
            "high_price": row["high_price"],
            "low_price": row["low_price"],
            "close_price": row["close_price"],
            "adjusted_close": row["adjusted_close"],
            "volume": row["volume"]
        })

    # ------------------------------------------------
    # 6. PostgreSQL bulk upsert
    # ------------------------------------------------

    # stmt = insert(StockPrice).values(records)

    # stmt = stmt.on_conflict_do_update(
    #     constraint="uq_stock_price_date",
    #     set_={
    #         "open_price": stmt.excluded.open_price,
    #         "high_price": stmt.excluded.high_price,
    #         "low_price": stmt.excluded.low_price,
    #         "close_price": stmt.excluded.close_price,
    #         "adjusted_close": stmt.excluded.adjusted_close,
    #         "volume": stmt.excluded.volume
    #     }
    # )

    stmt = insert(StockPrice).values(records)

    stmt = stmt.on_conflict_do_update(
    index_elements=[
        "stock_id",
        "trading_date"
    ],
    set_={
        "open_price": stmt.excluded.open_price,
        "high_price": stmt.excluded.high_price,
        "low_price": stmt.excluded.low_price,
        "close_price": stmt.excluded.close_price,
        "adjusted_close": stmt.excluded.adjusted_close,
        "volume": stmt.excluded.volume
    }
)
    
    db.execute(stmt)

    db.commit()

    return {
        "symbol": symbol,
        "stock_id": stock.id,
        "downloaded_records": len(records),
        "inserted_or_updated_records": len(records),
        "latest_date": str(
            data["trading_date"].max()
        )
    }