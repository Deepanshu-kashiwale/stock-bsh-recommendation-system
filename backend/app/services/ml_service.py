import os
import joblib
import pandas as pd
import numpy as np

from sqlalchemy.orm import Session
from sqlalchemy import text

from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import LabelEncoder
from app.models.model_performance import ModelPerformance

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

from app.services.labeling_service import (
    prepare_ml_dataset
)

from app.services.backtesting_service import (
    calculate_backtest_metrics,calculate_buy_and_hold_metrics
)


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

MODEL_DIR = "saved_models"

os.makedirs(
    MODEL_DIR,
    exist_ok=True
)

# ---------------------------------------------------------
# FEATURE COLUMNS
# ---------------------------------------------------------

FEATURE_COLUMNS = [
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


# ---------------------------------------------------------
# MODEL DEFINITIONS
# ---------------------------------------------------------

def get_models():

    models = {

        "Logistic Regression": Pipeline([
            (
                "scaler",
                StandardScaler()
            ),
            (
                "model",
                LogisticRegression(
                    max_iter=2000,
                    random_state=42
                )
            )
        ]),

        "Decision Tree":
            DecisionTreeClassifier(
                max_depth=8,
                random_state=42
            ),

        "Random Forest":
            RandomForestClassifier(
                n_estimators=200,
                max_depth=12,
                random_state=42,
                n_jobs=-1
            ),

        "SVM": Pipeline([
            (
                "scaler",
                StandardScaler()
            ),
            (
                "model",
                SVC(
                    probability=True,
                    random_state=42
                )
            )
        ]),

        "XGBoost":
            XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="multi:softprob",
                num_class=3,
                eval_metric="mlogloss",
                random_state=42,
                n_jobs=-1
            ),

        "LightGBM":
            LGBMClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.05,
                random_state=42,
                verbosity=-1
            )
    }

    return models


# ---------------------------------------------------------
# TIME-BASED TRAIN / TEST SPLIT
# ---------------------------------------------------------

def time_based_split(
    X,
    y,
    train_ratio=0.80
):

    split_index = int(
        len(X) * train_ratio
    )

    X_train = X.iloc[:split_index]
    X_test = X.iloc[split_index:]

    y_train = y.iloc[:split_index]
    y_test = y.iloc[split_index:]

    return (
        X_train,
        X_test,
        y_train,
        y_test
    )


# ---------------------------------------------------------
# ROC-AUC
# ---------------------------------------------------------

def calculate_roc_auc(
    model,
    X_test,
    y_test
):

    try:

        probabilities = model.predict_proba(
            X_test
        )

        return roc_auc_score(
            y_test,
            probabilities,
            multi_class="ovr"
        )

    except Exception as e:

        print(
            "ROC-AUC calculation failed:",
            e
        )

        return None


# ---------------------------------------------------------
# TRAIN ALL MODELS FOR ONE STOCK
# ---------------------------------------------------------

def train_all_models(
    db: Session,
    symbol: str,
    threshold: float ,
    future_days: int
):
    stock_result = db.execute(
    text("""
        SELECT id
        FROM stocks
        WHERE symbol = :symbol
    """),
    {"symbol": symbol}
    ).first()

    if not stock_result:
        raise ValueError(
            f"Stock not found: {symbol}"
        )

    stock_id = stock_result[0]

    print(
        f"\nPreparing ML dataset for {symbol}"
    )

    # -----------------------------------------------------
    # PREPARE DATASET
    # -----------------------------------------------------

    data, X, y = prepare_ml_dataset(
        db=db,
        symbol=symbol,
        threshold=threshold,
        future_days=future_days
    )

    print(
        f"Total ML records: {len(data)}"
    )

    print("\nOriginal class distribution:")
    print(
        y.value_counts()
    )


    # -----------------------------------------------------
    # ENCODE BUY / HOLD / SELL
    # -----------------------------------------------------

    label_encoder = LabelEncoder()

    y_encoded = pd.Series(
        label_encoder.fit_transform(y),
        index=y.index
    )

    print("\nClass encoding:")

    for class_name, class_number in zip(
        label_encoder.classes_,
        range(len(label_encoder.classes_))
    ):

        print(
            f"{class_name} = {class_number}"
        )


    # -----------------------------------------------------
    # TIME-BASED SPLIT
    # -----------------------------------------------------

    (
        X_train,
        X_test,
        y_train,
        y_test
    ) = time_based_split(
        X,
        y_encoded,
        train_ratio=0.80
    )


    # -----------------------------------------------------
    # GET TEST FUTURE RETURNS
    # -----------------------------------------------------

    split_index = int(
        len(data) * 0.80
    )

    test_data = data.iloc[
        split_index:
    ]

    # y_test_returns = (
    #     test_data["future_return"].values
    # )
    y_test_returns = test_data["daily_return"].values

    # Buy & Hold benchmark
    buy_and_hold_metrics = calculate_buy_and_hold_metrics(
        y_test_returns
    )
    
    
    print(
        f"\nTraining records: {len(X_train)}"
    )

    print(
        f"Testing records: {len(X_test)}"
    )


    # ---------------------------------------------------------
    # SAFETY CHECK
    # ---------------------------------------------------------

    if len(y_test_returns) != len(X_test):

        raise ValueError(
            "Mismatch between test features and "
            "future returns."
        )


    # ---------------------------------------------------------
    # TRAIN MODELS
    # ---------------------------------------------------------

    models = get_models()

    results = []


    for model_name, model in models.items():

        print(
            f"\nTraining {model_name}..."
        )

        try:

            # -------------------------------------------------
            # TRAIN
            # -------------------------------------------------

            model.fit(
                X_train,
                y_train
            )


            # -------------------------------------------------
            # PREDICTION
            # -------------------------------------------------

            predictions = model.predict(
                X_test
            )
            print(
                f"{model_name} prediction distribution:"
            )

            print(
                pd.Series(predictions).value_counts()
            )

            print(
                f"{model_name} decoded predictions:"
            )

            decoded_predictions = label_encoder.inverse_transform(
                predictions
            )

            print(
                pd.Series(decoded_predictions).value_counts()
            )

           
            # -------------------------------------------------
            # CLASSIFICATION METRICS
            # -------------------------------------------------

            accuracy = accuracy_score(
                y_test,
                predictions
            )

            precision = precision_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            )

            recall = recall_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            )

            f1 = f1_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            )


            # -------------------------------------------------
            # ROC-AUC
            # -------------------------------------------------

            roc_auc = calculate_roc_auc(
                model,
                X_test,
                y_test
            )


            # -------------------------------------------------
            # BACKTESTING METRICS
            
            print(
                f"{model_name} test returns sample:"
            )

            print(
                y_test_returns[:10]
            )

            print(
                f"{model_name} prediction sample:"
            )

            print(
                decoded_predictions[:10]
            )
            # -------------------------------------------------

            backtest_metrics = calculate_backtest_metrics(
                y_test_returns,
                predictions,
                label_encoder
            )


            # -------------------------------------------------
            # SAVE MODEL
            # -------------------------------------------------

            filename = (
                model_name
                .lower()
                .replace(" ", "_")
                .replace("-", "_")
                + ".joblib"
            )

            model_path = os.path.join(
                MODEL_DIR,
                f"{symbol}_{filename}"
            )


            joblib.dump(
                {
                    "model": model,
                    "label_encoder": label_encoder,
                    "features": FEATURE_COLUMNS,
                    "threshold": threshold,
                    "future_days": future_days,
                    "accuracy": accuracy,
                    "f1": f1,
                    "precision": precision,
                    "recall": recall,
                },
                model_path
            )


            # -------------------------------------------------
            # RESULT
            # -------------------------------------------------

            result = {

                "model_name": model_name,

                # Classification metrics
                "accuracy": accuracy,
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "roc_auc": roc_auc,

                # Financial / backtesting metrics
                "cumulative_return":
                    backtest_metrics[
                        "cumulative_return"
                    ],

                "annualized_return":
                    backtest_metrics[
                        "annualized_return"
                    ],
                    
                "win_rate":
                    backtest_metrics[
                        "win_rate"
                    ],

                "sharpe_ratio":
                    backtest_metrics[
                        "sharpe_ratio"
                    ],

                "max_drawdown":
                    backtest_metrics[
                        "max_drawdown"
                    ],

                "total_trades":
                    backtest_metrics[
                        "total_trades"
                    ],

                # Saved model
                "model_path": model_path
            }


            results.append(
                result
            )

            performance = ModelPerformance(

            stock_id=stock_id,

            model_name=model_name,

            threshold=threshold,

            future_days=future_days,

            train_records=len(X_train),

            test_records=len(X_test),

            accuracy=accuracy,

            precision_score=precision,

            recall_score=recall,

            f1_score=f1,

            roc_auc=roc_auc,

            cumulative_return=
                backtest_metrics[
                    "cumulative_return"
                ],

            annualized_return=
                backtest_metrics[
                    "annualized_return"
                ],

            win_rate=
                backtest_metrics[
                    "win_rate"
                ],

            sharpe_ratio=
                backtest_metrics[
                    "sharpe_ratio"
                ],

            max_drawdown=
                backtest_metrics[
                    "max_drawdown"
                ],

            total_trades=
                backtest_metrics[
                    "total_trades"
                ],

            model_path=model_path
            )

            db.add(performance)
            # -------------------------------------------------
            # PRINT RESULTS
            # -------------------------------------------------

            print(
                f"{model_name}: "
                f"Accuracy={accuracy:.4f}, "
                f"Precision={precision:.4f}, "
                f"Recall={recall:.4f}, "
                f"F1={f1:.4f}, "
                f"ROC-AUC={roc_auc}"
            )

            print(
                f"{model_name} Backtest: "
                f"Cumulative Return="
                f"{backtest_metrics['cumulative_return']:.4f}, "
                f"Win Rate="
                f"{backtest_metrics['win_rate']:.4f}, "
                f"Sharpe="
                f"{backtest_metrics['sharpe_ratio']:.4f}, "
                f"Max Drawdown="
                f"{backtest_metrics['max_drawdown']:.4f}, "
                f"Trades="
                f"{backtest_metrics['total_trades']}"
            )


        except Exception as e:

            print(
                f"{model_name} failed: {e}"
            )

        db.commit()
    # ---------------------------------------------------------
    # FINAL RESPONSE
    # ---------------------------------------------------------

    return {

        "symbol": symbol.upper(),

        "threshold": threshold,

        "future_days": future_days,

        "total_records": len(data),

        "train_records": len(X_train),

        "test_records": len(X_test),

        "class_mapping": {
            class_name: int(class_number)
            for class_number, class_name
            in enumerate(
                label_encoder.classes_
            )
        },
        
        "buy_and_hold": buy_and_hold_metrics,

        "results": results
    }