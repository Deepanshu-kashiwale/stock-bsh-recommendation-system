# import os
# import joblib
# import pandas as pd
# from sqlalchemy import text
# from sqlalchemy.orm import Session


# MODEL_MAP = {
#     "Logistic Regression": "logistic_regression",
#     "Decision Tree": "decision_tree",
#     "Random Forest": "random_forest",
#     "SVM": "svm",
#     "XGBoost": "xgboost",
#     "LightGBM": "lightgbm"
# }


# def get_latest_features(db: Session, symbol: str):

#     query = text("""
#         SELECT
#             sp.open_price,
#             sp.high_price,
#             sp.low_price,
#             sp.close_price,
#             sp.volume,

#             ti.sma_20,
#             ti.sma_50,
#             ti.ema_20,
#             ti.ema_50,
#             ti.rsi_14,
#             ti.macd,
#             ti.macd_signal,
#             ti.macd_histogram,
#             ti.bollinger_upper,
#             ti.bollinger_middle,
#             ti.bollinger_lower,
#             ti.atr_14,
#             ti.obv,
#             ti.daily_return,
#             ti.volatility,

#             sp.trading_date

#         FROM stocks s
#         JOIN stock_prices sp
#             ON s.id = sp.stock_id
#         JOIN technical_indicators ti
#             ON sp.stock_id = ti.stock_id
#             AND sp.trading_date = ti.trading_date

#         WHERE s.symbol = :symbol

#         ORDER BY sp.trading_date DESC

#         LIMIT 1
#     """)

#     result = db.execute(
#         query,
#         {"symbol": symbol}
#     ).mappings().first()

#     if not result:
#         raise ValueError(
#             f"No technical data found for {symbol}"
#         )

#     return result


# def predict_stock(
#     db: Session,
#     symbol: str,
#     model_name: str
# ):

#     if model_name not in MODEL_MAP:
#         raise ValueError(
#             f"Invalid model. Choose from: {list(MODEL_MAP.keys())}"
#         )

#     latest_data = get_latest_features(db, symbol)

#     model_file = MODEL_MAP[model_name]

#     model_path = os.path.join(
#         "saved_models",
#         f"{symbol}_{model_file}.joblib"
#     )

#     if not os.path.exists(model_path):
#         raise FileNotFoundError(
#             f"Trained model not found: {model_path}"
#         )

#     saved_model = joblib.load(model_path)

#     model = saved_model["model"]
#     label_encoder = saved_model["label_encoder"]
#     feature_columns = saved_model["features"]

#     feature_data = {}

#     for feature in feature_columns:
#         feature_data[feature] = latest_data.get(feature)

#     X = pd.DataFrame(
#         [feature_data],
#         columns=feature_columns
#     )

#     X = X.apply(
#         pd.to_numeric,
#         errors="coerce"
#     )

#     if X.isnull().any().any():
#         missing = X.columns[
#             X.isnull().any()
#         ].tolist()

#         raise ValueError(
#             f"Missing feature values: {missing}"
#         )

#     prediction = model.predict(X)

#     predicted_class = label_encoder.inverse_transform(
#         prediction
#     )[0]

#     confidence = None

#     if hasattr(model, "predict_proba"):
#         probabilities = model.predict_proba(X)[0]
#         confidence = float(max(probabilities))

#     return {
#         "symbol": symbol,
#         "model": model_name,
#         "recommendation": predicted_class,
#         "confidence": confidence,
#         # "forecast_horizon": "5 trading days",
#         "forecast_horizon": f"{future_days} trading days",
#         "data_date": str(latest_data["trading_date"])
#     }
    
# def predict_all_stocks(
#     db: Session,
#     symbol: str
# ):
#     results = []

#     for model_name in MODEL_MAP.keys():

#         try:
#             result = predict_stock(
#                 db=db,
#                 symbol=symbol,
#                 model_name=model_name
#             )

#             results.append(result)

#         except Exception as e:

#             results.append({
#                 "symbol": symbol,
#                 "model": model_name,
#                 "recommendation": None,
#                 "confidence": None,
#                 "error": str(e)
#             })

#     return {
#         "symbol": symbol,
#         "forecast_horizon": "5 trading days",
#         "models": results
#     }

import os
import joblib
import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


MODEL_MAP = {
    "Logistic Regression": "logistic_regression",
    "Decision Tree": "decision_tree",
    "Random Forest": "random_forest",
    "SVM": "svm",
    "XGBoost": "xgboost",
    "LightGBM": "lightgbm"
}


def get_latest_features(db: Session, symbol: str):

    query = text("""
        SELECT
            sp.open_price,
            sp.high_price,
            sp.low_price,
            sp.close_price,
            sp.volume,

            ti.sma_20,
            ti.sma_50,
            ti.ema_20,
            ti.ema_50,
            ti.rsi_14,
            ti.macd,
            ti.macd_signal,
            ti.macd_histogram,
            ti.bollinger_upper,
            ti.bollinger_middle,
            ti.bollinger_lower,
            ti.atr_14,
            ti.obv,
            ti.daily_return,
            ti.volatility,

            sp.trading_date

        FROM stocks s

        JOIN stock_prices sp
            ON s.id = sp.stock_id

        JOIN technical_indicators ti
            ON sp.stock_id = ti.stock_id
            AND sp.trading_date = ti.trading_date

        WHERE s.symbol = :symbol

        ORDER BY sp.trading_date DESC

        LIMIT 1
    """)

    result = db.execute(
        query,
        {"symbol": symbol}
    ).mappings().first()

    if not result:
        raise ValueError(
            f"No technical data found for {symbol}"
        )

    return result


def predict_stock(
    db: Session,
    symbol: str,
    model_name: str
):

    if model_name not in MODEL_MAP:
        raise ValueError(
            f"Invalid model. Choose from: {list(MODEL_MAP.keys())}"
        )

    latest_data = get_latest_features(db, symbol)

    model_file = MODEL_MAP[model_name]

    model_path = os.path.join(
        "saved_models",
        f"{symbol}_{model_file}.joblib"
    )

    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Trained model not found: {model_path}"
        )

    saved_model = joblib.load(model_path)

    # Load saved model components
    model = saved_model["model"]
    label_encoder = saved_model["label_encoder"]
    feature_columns = saved_model["features"]

    # Load training configuration
    future_days = saved_model.get("future_days", 5)
    threshold = saved_model.get("threshold", 0.03)

    # Prepare latest feature data
    feature_data = {}

    for feature in feature_columns:
        feature_data[feature] = latest_data.get(feature)

    X = pd.DataFrame(
        [feature_data],
        columns=feature_columns
    )

    X = X.apply(
        pd.to_numeric,
        errors="coerce"
    )

    if X.isnull().any().any():

        missing = X.columns[
            X.isnull().any()
        ].tolist()

        raise ValueError(
            f"Missing feature values: {missing}"
        )

    # Prediction
    prediction = model.predict(X)

    predicted_class = label_encoder.inverse_transform(
        prediction
    )[0]

    # Confidence
    confidence = None

    if hasattr(model, "predict_proba"):

        probabilities = model.predict_proba(X)[0]

        confidence = float(
            max(probabilities)
        )

    return {
        "symbol": symbol,
        "model": model_name,
        "recommendation": predicted_class,
        "confidence": confidence,
        "forecast_horizon": f"{future_days} trading days",
        "threshold": threshold,
        "data_date": str(
            latest_data["trading_date"]
        )
    }


def predict_all_stocks(
    db: Session,
    symbol: str
):

    results = []

    for model_name in MODEL_MAP.keys():

        try:

            result = predict_stock(
                db=db,
                symbol=symbol,
                model_name=model_name
            )

            results.append(result)

        except Exception as e:

            results.append({
                "symbol": symbol,
                "model": model_name,
                "recommendation": None,
                "confidence": None,
                "error": str(e)
            })

    # Get horizon from first successful model
    forecast_horizon = None

    for result in results:

        if result.get("forecast_horizon"):
            forecast_horizon = result["forecast_horizon"]
            break

    if forecast_horizon is None:
        forecast_horizon = "Unknown"

    return {
        "symbol": symbol,
        "forecast_horizon": forecast_horizon,
        "models": results
    }