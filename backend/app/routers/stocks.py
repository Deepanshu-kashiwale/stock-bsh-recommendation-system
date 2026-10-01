from sqlalchemy import text

from app.services.indicator_service import (
    generate_indicators_for_stock
)
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.yahoo_finance import fetch_stock_data
from app.services.stock_data_service import insert_stock_data
from app.services.labeling_service import prepare_ml_dataset
from app.services.ml_service import train_all_models
from app.services.pipeline_service import run_stock_pipeline
from app.services.predection_service import (
    predict_stock,
    predict_all_stocks
)

router = APIRouter(
    prefix="/stocks",
    tags=["Stocks"]
)


# Complete 10-stock universe
STOCK_UNIVERSE = {
    "RELIANCE.NS": {
        "company_name": "Reliance Industries Limited",
        "sector": "Oil & Gas"
    },
    "TCS.NS": {
        "company_name": "Tata Consultancy Services Limited",
        "sector": "Information Technology"
    },
    "INFY.NS": {
        "company_name": "Infosys Limited",
        "sector": "Information Technology"
    },
    "HDFCBANK.NS": {
        "company_name": "HDFC Bank Limited",
        "sector": "Financial Services"
    },
    "ICICIBANK.NS": {
        "company_name": "ICICI Bank Limited",
        "sector": "Financial Services"
    },
    "SBIN.NS": {
        "company_name": "State Bank of India",
        "sector": "Financial Services"
    },
    "ITC.NS": {
        "company_name": "ITC Limited",
        "sector": "FMCG"
    },
    "BHARTIARTL.NS": {
        "company_name": "Bharti Airtel Limited",
        "sector": "Telecommunication"
    },
    "LT.NS": {
        "company_name": "Larsen & Toubro Limited",
        "sector": "Construction & Engineering"
    },
    "MARUTI.NS": {
        "company_name": "Maruti Suzuki India Limited",
        "sector": "Automobile"
    }
}


@router.get("/universe")
def get_stock_universe():
    """
    Return the complete stock universe.
    """

    return {
        "count": len(STOCK_UNIVERSE),
        "stocks": [
            {
                "symbol": symbol,
                "company_name": information["company_name"],
                "sector": information["sector"]
            }
            for symbol, information in STOCK_UNIVERSE.items()
        ]
    }


@router.post("/run-pipeline")
def run_pipeline_for_all_stocks(
    threshold: float = Query(0.03, gt=0, lt=1),
    future_days: int = Query(5, ge=1, le=252),
    db: Session = Depends(get_db)
):
    """Refresh data, indicators, and models for every configured stock."""
    results = []

    for symbol, information in STOCK_UNIVERSE.items():
        try:
            result = run_stock_pipeline(
                db=db,
                symbol=symbol,
                company_name=information["company_name"],
                sector=information["sector"],
                threshold=threshold,
                future_days=future_days
            )

            results.append({
                "status": "success",
                **result
            })

        except Exception as e:
            db.rollback()
            results.append({
                "symbol": symbol,
                "status": "failed",
                "error": str(e)
            })

    return {
        "threshold": threshold,
        "future_days": future_days,
        "total_stocks": len(STOCK_UNIVERSE),
        "successful": sum(result["status"] == "success" for result in results),
        "failed": sum(result["status"] == "failed" for result in results),
        "results": results
    }
  
@router.get("/{symbol}/predict")
def predict(
    symbol: str,
    model: str = "XGBoost",
    db: Session = Depends(get_db)
):

    try:

        result = predict_stock(
            db=db,
            symbol=symbol,
            model_name=model
        )

        return result

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    
@router.get("/{symbol}/predict-all")
def predict_all(
    symbol: str,
    db: Session = Depends(get_db)
):

    try:

        return predict_all_stocks(
            db=db,
            symbol=symbol
        )

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    
@router.post("/{symbol}/train-models")
def train_models(
    symbol: str,
    threshold: float = Query(0.03, gt=0, lt=1),
    future_days: int = Query(5, ge=1, le=252),
    db: Session = Depends(get_db)
):

    try:

        result = train_all_models(
            db=db,
            symbol=symbol,
            threshold=threshold,
            future_days=future_days
        )

        return result

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
        
@router.post("/train-all-models")
def train_all_models_for_all_stocks(
    threshold: float = Query(0.03, gt=0, lt=1),
    future_days: int = Query(5, ge=1, le=252),
    db: Session = Depends(get_db)
):
    stocks = db.execute(
        text("SELECT symbol FROM stocks")
    ).scalars().all()

    results = []

    for symbol in stocks:
        try:
            result = train_all_models(
                db=db,
                symbol=symbol,
                threshold=threshold,
                future_days=future_days
            )

            results.append({
                "symbol": symbol,
                "status": "success",
                "result": result
            })

        except Exception as e:
            results.append({
                "symbol": symbol,
                "status": "failed",
                "error": str(e)
            })

    return {
        "total_stocks": len(stocks),
        "threshold": threshold,
        "future_days": future_days,
        "results": results
    }   
@router.get("/{symbol}/ml-dataset-preview")
def ml_dataset_preview(
    symbol: str,
    threshold: float = Query(0.03, gt=0, lt=1),
    future_days: int = Query(5, ge=1, le=252),
    db: Session = Depends(get_db)
):
    try:

        data, X, y = prepare_ml_dataset(
            db=db,
            symbol=symbol,
            threshold=threshold,
            future_days=future_days
        )

        return {
            "symbol": symbol.upper(),
            "threshold": threshold,
            "future_days": future_days,
            "total_records": len(data),

            "class_distribution": {
                "BUY": int(
                    (y == "BUY").sum()
                ),
                "HOLD": int(
                    (y == "HOLD").sum()
                ),
                "SELL": int(
                    (y == "SELL").sum()
                )
            },

            "features": list(X.columns),

            "preview": data[
                [
                    "trading_date",
                    "close_price",
                    "future_close",
                    "future_return",
                    "recommendation"
                ]
            ].tail(10).to_dict(
                orient="records"
            )
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
@router.post("/{symbol}/indicators")
def generate_stock_indicators(
    symbol: str,
    db: Session = Depends(get_db)
):

    symbol = symbol.upper()

    if symbol not in STOCK_UNIVERSE:
        raise HTTPException(
            status_code=404,
            detail=f"{symbol} is not in the configured stock universe"
        )

    try:

        result = generate_indicators_for_stock(
            db=db,
            symbol=symbol
        )

        return result

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/indicators-all")
def generate_all_indicators(
    db: Session = Depends(get_db)
):

    results = []

    for symbol in STOCK_UNIVERSE:

        try:

            result = generate_indicators_for_stock(
                db=db,
                symbol=symbol
            )

            results.append({
                "status": "success",
                **result
            })

        except Exception as e:

            db.rollback()

            results.append({
                "status": "failed",
                "symbol": symbol,
                "error": str(e)
            })

    successful = sum(
        1
        for result in results
        if result["status"] == "success"
    )

    failed = sum(
        1
        for result in results
        if result["status"] == "failed"
    )

    return {
        "total_stocks": len(STOCK_UNIVERSE),
        "successful": successful,
        "failed": failed,
        "results": results
    }
    
@router.get("/{symbol}/preview")
def preview_stock_data(symbol: str):

    symbol = symbol.upper()

    try:
        data = fetch_stock_data(
            symbol=symbol
        )

        return {
            "symbol": symbol,
            "records": len(data),
            "first_date": str(data["trading_date"].iloc[0]),
            "last_date": str(data["trading_date"].iloc[-1]),
            "data": data.tail(5).to_dict(
                orient="records"
            )
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/{symbol}/import")
def import_stock_data(
    symbol: str,
    db: Session = Depends(get_db)
):

    symbol = symbol.upper()

    # Check whether requested stock belongs to our universe
    if symbol not in STOCK_UNIVERSE:
        raise HTTPException(
            status_code=404,
            detail={
                "message": "Stock is not part of the configured universe.",
                "symbol": symbol,
                "available_symbols": list(STOCK_UNIVERSE.keys())
            }
        )

    information = STOCK_UNIVERSE[symbol]

    try:

        result = insert_stock_data(
            db=db,
            symbol=symbol,
            company_name=information["company_name"],
            sector=information["sector"]
        )

        return result

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/import-all")
def import_all_stocks(
    db: Session = Depends(get_db)
):

    results = []

    for symbol, information in STOCK_UNIVERSE.items():

        try:

            result = insert_stock_data(
                db=db,
                symbol=symbol,
                company_name=information["company_name"],
                sector=information["sector"]
            )

            results.append({
                "status": "success",
                **result
            })

        except Exception as e:

            db.rollback()

            results.append({
                "status": "failed",
                "symbol": symbol,
                "error": str(e)
            })

    successful = sum(
        1 for result in results
        if result["status"] == "success"
    )

    failed = sum(
        1 for result in results
        if result["status"] == "failed"
    )

    return {
        "total_stocks": len(STOCK_UNIVERSE),
        "successful": successful,
        "failed": failed,
        "results": results
    }