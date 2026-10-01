from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import engine
from app.routers.stocks import router as stocks_router
from app.routers.auth import router as auth_router


app = FastAPI(
    title="Stock Buy/Hold/Sell Recommendation System",
    version="1.0.0"
)

# =========================
# CORS CONFIGURATION
# =========================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)

app.include_router(stocks_router)
app.include_router(auth_router)


@app.get("/")
def root():
    return {
        "message": "Stock Recommendation API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "API is running"
    }


@app.get("/health/db")
def database_health_check():

    try:

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "Database connection successful"
        }

    except Exception as e:

        return {
            "status": "Database connection failed",
            "error": str(e)
        }