from sqlalchemy.orm import Session

from app.services.indicator_service import generate_indicators_for_stock
from app.services.ml_service import train_all_models
from app.services.stock_data_service import insert_stock_data


def run_stock_pipeline(
    db: Session,
    symbol: str,
    company_name: str,
    sector: str,
    threshold: float,
    future_days: int
):
    """Refresh prices, rebuild indicators, and train models for one stock."""
    symbol = symbol.upper()

    import_result = insert_stock_data(
        db=db,
        symbol=symbol,
        company_name=company_name,
        sector=sector
    )

    indicator_result = generate_indicators_for_stock(
        db=db,
        symbol=symbol
    )

    training_result = train_all_models(
        db=db,
        symbol=symbol,
        threshold=threshold,
        future_days=future_days
    )

    return {
        "symbol": symbol,
        "import": import_result,
        "indicators": indicator_result,
        "training": training_result
    }
