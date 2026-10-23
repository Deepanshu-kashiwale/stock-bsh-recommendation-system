import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import { adminApi, stockApi } from "../api";

export default function AdminDashboard() {
  const [threshold, setThreshold] = useState(0.03);
  const [futureDays, setFutureDays] = useState(5);
  const [running, setRunning] = useState(false);
  const [status, setStatus] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    loadStatus();
  }, []);

  const loadStatus = async () => {
    try {
      const res = await adminApi.pipelineStatus();
      setStatus(res.data);
    } catch {
      setStatus({ status: "Backend status endpoint not connected" });
    }
  };

  const runPipeline = async () => {
    setError("");
    setRunning(true);

    try {
      const res = await adminApi.runPipeline(
        Number(threshold),
        Number(futureDays)
      );
      setStatus(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Pipeline execution failed.");
    } finally {
      setRunning(false);
    }
  };

  const trainSingle = async () => {
    setError("");
    setRunning(true);

    try {
      const symbols = [
        "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS",
        "ICICIBANK.NS", "SBIN.NS", "ITC.NS", "LT.NS",
        "BHARTIARTL.NS", "MARUTI.NS"
      ];

      const results = [];
      for (const symbol of symbols) {
        try {
          const res = await stockApi.train(symbol, Number(threshold), Number(futureDays));
          results.push({ symbol, status: "success", result: res.data });
        } catch (err) {
          results.push({
            symbol,
            status: "failed",
            error: err.response?.data?.detail || err.message
          });
        }
      }

      setStatus({
        operation: "Train All Stocks",
        total_stocks: results.length,
        results
      });
    } finally {
      setRunning(false);
    }
  };

  return (
    <>
      <Navbar title="Admin Portal" admin />

      <main className="container-fluid px-4 py-4 dashboard-bg">
        <div className="mb-4">
          <h3 className="fw-bold mb-1">Administration</h3>
          <p className="text-muted">
            Manage data import, indicator generation, and model training.
          </p>
        </div>

        {error && <div className="alert alert-danger">{error}</div>}

        <div className="row g-4">
          <div className="col-lg-7">
            <div className="card dashboard-card">
              <div className="card-body p-4">
                <h5 className="fw-bold mb-4">
                  <i className="bi bi-arrow-repeat me-2"></i>
                  Complete Data Pipeline
                </h5>

                <div className="pipeline-flow mb-4">
                  <div>Yahoo Finance</div>
                  <i className="bi bi-arrow-right"></i>
                  <div>Import</div>
                  <i className="bi bi-arrow-right"></i>
                  <div>Indicators</div>
                  <i className="bi bi-arrow-right"></i>
                  <div>Train</div>
                </div>

                <div className="row">
                  <div className="col-md-6">
                    <label className="form-label">Threshold</label>
                    <input
                      type="number"
                      step="0.01"
                      className="form-control"
                      value={threshold}
                      onChange={(e) => setThreshold(e.target.value)}
                    />
                  </div>
                  <div className="col-md-6">
                    <label className="form-label">Future Days</label>
                    <input
                      type="number"
                      min="1"
                      className="form-control"
                      value={futureDays}
                      onChange={(e) => setFutureDays(e.target.value)}
                    />
                  </div>
                </div>

                <button
                  className="btn btn-primary w-100 mt-4 py-2"
                  onClick={runPipeline}
                  disabled={running}
                >
                  {running ? (
                    <>
                      <span className="spinner-border spinner-border-sm me-2"></span>
                      Pipeline Running...
                    </>
                  ) : (
                    <>
                      <i className="bi bi-play-circle me-2"></i>
                      Run Import → Generate Indicators → Train Model 
                    </>
                  )}
                </button>

                <button
                  className="btn btn-outline-dark w-100 mt-2"
                  onClick={trainSingle}
                  disabled={running}
                >
                  <i className="bi bi-cpu me-2"></i>
                  Train Model
                </button>
              </div>
            </div>
          </div>

          <div className="col-lg-5">
            <div className="card dashboard-card h-100">
              <div className="card-body p-4">
                <h5 className="fw-bold mb-4">
                  <i className="bi bi-info-circle me-2"></i>
                  Pipeline Status
                </h5>

                <div className="status-box">
                  <div className="status-dot"></div>
                  <div>
                    <small className="text-muted">Current status</small>
                    <div className="fw-bold">
                      {running ? "RUNNING" : status?.status || "READY"}
                    </div>
                  </div>
                </div>

                {status && (
                  <pre className="result-json mt-3">
                    {JSON.stringify(status, null, 2)}
                  </pre>
                )}
              </div>
            </div>
          </div>
        </div>
      </main>
    </>
  );
}