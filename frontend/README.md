# Stock Recommendation Frontend

React + Vite frontend for the Stock Buy/Hold/Sell Recommendation System.

## 1. Install

```bash
npm install
```

## 2. Configure backend URL

Create `.env`:

```env
VITE_API_URL=http://127.0.0.1:8080
```

For deployment:

```env
VITE_API_URL=https://your-fastapi-backend.example.com
```

## 3. Run

```bash
npm run dev
```

## Portal access

- `/user` is the public user portal. No login is required.
- `/admin/login` is the hidden admin login route. Do not place a link to it in the public UI.
- `/admin` requires an admin JWT.
- Backend authentication/authorization is mandatory; hiding the route in React is not a security boundary.

## Expected backend API contract

### Login

`POST /api/auth/login`

Request:

```json
{
  "username": "admin",
  "password": "password"
}
```

Response:

```json
{
  "access_token": "JWT_TOKEN",
  "role": "admin",
  "username": "admin"
}
```

`role` must be `admin` or `user`.

### Stocks

`GET /api/stocks`

Either:

```json
["RELIANCE.NS", "TCS.NS"]
```

or:

```json
{
  "stocks": [
    {"symbol": "RELIANCE.NS"},
    {"symbol": "TCS.NS"}
  ]
}
```

### Train

`POST /api/stocks/train`

```json
{
  "symbol": "RELIANCE.NS",
  "threshold": 0.03,
  "future_days": 5
}
```

### Predict

`POST /api/stocks/predict`

```json
{
  "symbol": "RELIANCE.NS",
  "model_name": "Random Forest"
}
```

Expected prediction response should contain fields such as:

```json
{
  "symbol": "RELIANCE.NS",
  "model": "Random Forest",
  "recommendation": "BUY",
  "confidence": 0.81,
  "forecast_horizon": "5 trading days",
  "data_date": "2026-09-23"
}
```

### Admin pipeline

`POST /api/admin/pipeline/run`

```json
{
  "threshold": 0.03,
  "future_days": 5
}
```

This endpoint should execute your existing pipeline:

Yahoo Finance import -> technical indicators -> model training.

### Pipeline status

`GET /api/admin/pipeline/status`

## Important

The frontend does NOT perform ML itself. It only calls FastAPI.

Authentication and authorization must be enforced by FastAPI/JWT as well. The React route protection is only a UI layer and is not a security boundary.
