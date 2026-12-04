import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import ResultBadge from "../components/ResultBadge";
import { stockApi } from "../api";

const MODELS = [
  "Logistic Regression",
  "Decision Tree",
  "Random Forest",
  "SVM",
  "XGBoost",
  "LightGBM"
];

export default function UserDashboard() {
  const [stocks, setStocks] = useState([]);

  // Training stock
  const [symbol, setSymbol] = useState("");

  // Prediction stock - separate from training stock
  const [predictionStock, setPredictionStock] = useState("");

  const [threshold, setThreshold] = useState(0.03);
  const [futureDays, setFutureDays] = useState(5);

  const [model, setModel] = useState("Random Forest");

  const [trainResult, setTrainResult] = useState(null);
  const [prediction, setPrediction] = useState(null);

  const [loading, setLoading] = useState(false);
  const [predicting, setPredicting] = useState(false);

  const [error, setError] = useState("");

  useEffect(() => {
    loadStocks();
  }, []);

  const loadStocks = async () => {
    try {
      const res = await stockApi.getStocks();

      const data = res.data;
      const list = Array.isArray(data)
        ? data
        : data.stocks || [];

      setStocks(list);

      if (list.length) {
        const first =
          typeof list[0] === "string"
            ? list[0]
            : list[0].symbol;

        setSymbol(first);
        setPredictionStock(first);
      }

    } catch (err) {
      console.error("Failed to load stocks:", err);

      // Fallback universe
      const fallback = [
        "RELIANCE.NS",
        "TCS.NS",
        "INFY.NS",
        "HDFCBANK.NS",
        "ICICIBANK.NS",
        "SBIN.NS",
        "ITC.NS",
        "LT.NS",
        "BHARTIARTL.NS",
        "MARUTI.NS"
      ];

      setStocks(fallback);
      setSymbol(fallback[0]);
      setPredictionStock(fallback[0]);
    }
  };


  // ===============================
  // TRAIN MODEL
  // ===============================

  const train = async () => {
    if (!symbol) return;

    setError("");
    setPrediction(null);
    setLoading(true);

    try {
      const res = await stockApi.train(
        symbol,
        Number(threshold),
        Number(futureDays)
      );

      setTrainResult(res.data);

    } catch (err) {
      console.error("Training error:", err);

      setError(
        err.response?.data?.detail ||
        "Training failed."
      );

    } finally {
      setLoading(false);
    }
  };


  // ===============================
  // PREDICT STOCK
  // ===============================

  const predict = async () => {
    if (!predictionStock || !model) return;

    setError("");
    setPredicting(true);
    setPrediction(null);

    try {
      const res = await stockApi.predict(
        predictionStock,
        model
      );

      setPrediction(res.data);

    } catch (err) {
      console.error("Prediction error:", err);

      setError(
        err.response?.data?.detail ||
        "Prediction failed."
      );

    } finally {
      setPredicting(false);
    }
  };


  return (
    <>
      <Navbar title="Stock Recommendation System" />

      <main className="container-fluid px-4 py-4 dashboard-bg">

        <div className="mb-4">
          <h3 className="fw-bold mb-1">
            Stock Analysis
          </h3>

          <p className="text-muted">
            Select a stock, train the model, and generate
            a BUY / HOLD / SELL prediction.
          </p>
        </div>


        {error && (
          <div className="alert alert-danger">
            {error}
          </div>
        )}


        <div className="row g-4">

          {/* =========================================
              TRAINING SECTION
          ========================================== */}

          <div className="col-lg-5">

            <div className="card dashboard-card h-100">

              <div className="card-body p-4">

                <h5 className="fw-bold mb-4">
                  <i className="bi bi-sliders me-2"></i>
                  Model Configuration
                </h5>


                {/* Training Stock */}

                <label className="form-label">
                  Select Stock for Training
                </label>

                <select
                  className="form-select mb-3"
                  value={symbol}
                  onChange={(e) => {
                    setSymbol(e.target.value);
                    setTrainResult(null);
                  }}
                >

                  {stocks.map((item) => {

                    const value =
                      typeof item === "string"
                        ? item
                        : item.symbol;

                    return (
                      <option
                        key={value}
                        value={value}
                      >
                        {value}
                      </option>
                    );

                  })}

                </select>


                <div className="row">

                  <div className="col-6">

                    <label className="form-label">
                      Threshold
                    </label>

                    <div className="input-group mb-3">

                      <input
                        type="number"
                        step="0.01"
                        className="form-control"
                        value={threshold}
                        onChange={(e) =>
                          setThreshold(e.target.value)
                        }
                      />

                      <span className="input-group-text">
                        %
                      </span>

                    </div>

                  </div>


                  <div className="col-6">

                    <label className="form-label">
                      Future Days
                    </label>

                    <input
                      type="number"
                      min="1"
                      className="form-control mb-3"
                      value={futureDays}
                      onChange={(e) =>
                        setFutureDays(e.target.value)
                      }
                    />

                  </div>

                </div>


                <button
                  className="btn btn-primary w-100"
                  onClick={train}
                  disabled={loading || !symbol}
                >

                  {loading ? (
                    <>
                      <span className="spinner-border spinner-border-sm me-2"></span>
                      Training...
                    </>
                  ) : (
                    <>
                      <i className="bi bi-cpu me-2"></i>
                      Train Model
                    </>
                  )}

                </button>


                {trainResult && (

                  <div className="alert alert-success mt-3 mb-0">

                    <strong>{symbol}</strong>{" "}
                    training completed.

                  </div>

                )}

              </div>

            </div>

          </div>


          {/* =========================================
              PREDICTION SECTION
          ========================================== */}

          <div className="col-lg-7">

            <div className="card dashboard-card h-100">

              <div className="card-body p-4">

                <h5 className="fw-bold mb-4">
                  <i className="bi bi-magic me-2"></i>
                  Predict Stock
                </h5>


                {/* Prediction Stock Selection */}

                <label className="form-label">
                  Select Stock
                </label>

                <select
                  className="form-select mb-3"
                  value={predictionStock}
                  onChange={(e) => {
                    setPredictionStock(e.target.value);
                    setPrediction(null);
                    setError("");
                  }}
                >

                  <option value="">
                    -- Select Stock --
                  </option>

                  {stocks.map((item) => {

                    const value =
                      typeof item === "string"
                        ? item
                        : item.symbol;

                    const companyName =
                      typeof item === "string"
                        ? ""
                        : item.company_name;

                    return (
                      <option
                        key={value}
                        value={value}
                      >
                        {companyName
                          ? `${value} - ${companyName}`
                          : value}
                      </option>
                    );

                  })}

                </select>


                {/* Prediction Model */}

                <label className="form-label">
                  Select Prediction Model
                </label>

                <select
                  className="form-select mb-3"
                  value={model}
                  onChange={(e) => {
                    setModel(e.target.value);
                    setPrediction(null);
                  }}
                >

                  {MODELS.map((m) => (
                    <option
                      key={m}
                      value={m}
                    >
                      {m}
                    </option>
                  ))}

                </select>


                {/* Selected Stock Display */}

                <div className="selected-stock mb-4">

                  <div>

                    <small className="text-muted">
                      Selected Stock
                    </small>

                    <div className="fs-4 fw-bold">
                      {predictionStock || "—"}
                    </div>

                  </div>

                  <i className="bi bi-bar-chart-line fs-2"></i>

                </div>


                {/* Prediction Button */}

                <button
                  className="btn btn-dark w-100 mb-4"
                  onClick={predict}
                  disabled={
                    predicting ||
                    !predictionStock ||
                    !model
                  }
                >

                  {predicting ? (
                    <>
                      <span className="spinner-border spinner-border-sm me-2"></span>
                      Predicting...
                    </>
                  ) : (
                    <>
                      <i className="bi bi-lightning-charge me-2"></i>
                      Predict
                    </>
                  )}

                </button>


                {/* Prediction Result */}

                {prediction && (

                  <div className="prediction-result">

                    <div className="text-center">

                      <small className="text-muted">
                        Recommendation
                      </small>

                      <div className="my-2">
                        <ResultBadge
                          value={prediction.recommendation}
                        />
                      </div>

                      <div className="confidence">

                        Confidence:{" "}

                        {prediction.confidence != null
                          ? `${(
                              prediction.confidence * 100
                            ).toFixed(2)}%`
                          : "N/A"}

                      </div>
                      <div className="accuracy">
                        Accuracy:{" "}
                        {prediction.accuracy != null
                          ? `${(
                              prediction.accuracy * 100
                            ).toFixed(2)}%`
                          : "N/A"}

                      </div>

                    </div>


                    <hr />


                    <div className="row text-center">

                      <div className="col-6">

                        <small className="text-muted">
                          Stock
                        </small>

                        <div className="fw-semibold">
                          {prediction.symbol ||
                            predictionStock}
                        </div>

                      </div>


                      <div className="col-6">

                        <small className="text-muted">
                          Model
                        </small>

                        <div className="fw-semibold">
                          {prediction.model ||
                            model}
                        </div>

                      </div>

                    </div>


                    <hr />


                    <div className="row text-center">

                      <div className="col-6">

                        <small className="text-muted">
                          Forecast
                        </small>

                        <div className="fw-semibold">
                          {prediction.forecast_horizon ||
                            "N/A"}
                        </div>

                      </div>
                      
                      <div className="col-6">

                        <small className="text-muted">
                          Data Date
                        </small>

                        <div className="fw-semibold">
                          {prediction.data_date ||
                            "N/A"}
                        </div>

                      </div>
                      
                    </div>

                    <hr />

                    <div className="row text-center">

                      <div className="col-6">

                        <small className="text-muted">
                          Recall
                        </small>

                        <div className="fw-semibold">
                          {prediction.recall != null
                            ? `${(
                                prediction.recall * 100
                              ).toFixed(1)}%`
                            : "N/A"}
                        </div>
                      </div>

                      
                      <div className="col-6">
                        <small className="text-muted">Threshold</small>
                        <div className="fw-semibold">
                          {prediction.threshold != null
                            ? `${(prediction.threshold * 100).toFixed(1)}%`
                            : "N/A"}
                        </div>

                      </div>
                      
                    </div>
                    <hr />
                    <div className="row text-center ">
                      <div className="col-6">

                        <small className="text-muted">
                          F1 Score
                        </small>  

                        <div className="fw-semibold">
                          {prediction.f1 != null
                            ? `${(
                                prediction.f1 * 100
                              ).toFixed(1)}%`
                            : "N/A"}
                        </div>
                      </div>
                      <div className="col-6">

                        <small className="text-muted">
                          Precision
                        </small>
                        <div className="fw-semibold">
                          {prediction.precision != null
                            ? `${(
                                prediction.precision * 100
                              ).toFixed(1)}%`
                            : "N/A"}
                        </div>
                      </div>
                    </div>

                  </div>

                )}

              </div>

            </div>

          </div>

        </div>


        {/* =========================================
            TRAINING RESULT
        ========================================== */}

        {trainResult && (

          <div className="card dashboard-card mt-4">

            <div className="card-body p-4">

              <h5 className="fw-bold mb-3">
                Training Result
              </h5>

              <pre className="result-json">
                {JSON.stringify(
                  trainResult,
                  null,
                  2
                )}
              </pre>

            </div>

          </div>

        )}

      </main>
    </>
  );
}