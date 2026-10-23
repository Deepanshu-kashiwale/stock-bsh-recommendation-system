CREATE DATABASE stock_recommendation_db;

-- =========================================
-- 1. STOCK MASTER TABLE
-- =========================================

CREATE TABLE stocks (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL UNIQUE,
    company_name VARCHAR(150) NOT NULL,
    sector VARCHAR(100),
    exchange VARCHAR(20) DEFAULT 'NSE',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- =========================================
-- 2. HISTORICAL STOCK PRICE TABLE
-- =========================================

CREATE TABLE stock_prices (
    id BIGSERIAL PRIMARY KEY,

    stock_id INTEGER NOT NULL,

    trading_date DATE NOT NULL,

    open_price NUMERIC(15,4),
    high_price NUMERIC(15,4),
    low_price NUMERIC(15,4),
    close_price NUMERIC(15,4),
    adjusted_close NUMERIC(15,4),

    volume BIGINT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_stock_prices_stock
        FOREIGN KEY (stock_id)
        REFERENCES stocks(id)
        ON DELETE CASCADE,

    CONSTRAINT unique_stock_date
        UNIQUE (stock_id, trading_date)
);


-- =========================================
-- 3. TECHNICAL INDICATORS TABLE
-- =========================================

CREATE TABLE technical_indicators (
    id BIGSERIAL PRIMARY KEY,

    stock_id INTEGER NOT NULL,

    trading_date DATE NOT NULL,

    -- Moving Averages
    sma_20 NUMERIC(15,6),
    sma_50 NUMERIC(15,6),

    ema_20 NUMERIC(15,6),
    ema_50 NUMERIC(15,6),

    -- Momentum
    rsi_14 NUMERIC(10,6),

    -- MACD
    macd NUMERIC(15,6),
    macd_signal NUMERIC(15,6),
    macd_histogram NUMERIC(15,6),

    -- Volatility
    bollinger_upper NUMERIC(15,6),
    bollinger_middle NUMERIC(15,6),
    bollinger_lower NUMERIC(15,6),

    atr_14 NUMERIC(15,6),

    -- Volume
    obv NUMERIC(20,4),

    -- Additional features
    daily_return NUMERIC(12,6),
    volatility NUMERIC(12,6),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_indicators_stock
        FOREIGN KEY (stock_id)
        REFERENCES stocks(id)
        ON DELETE CASCADE,

    CONSTRAINT unique_indicator_date
        UNIQUE (stock_id, trading_date)
);


-- =========================================
-- 4. PREDICTIONS TABLE
-- =========================================

CREATE TABLE predictions (
    id BIGSERIAL PRIMARY KEY,

    stock_id INTEGER NOT NULL,

    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    recommendation VARCHAR(10) NOT NULL,

    confidence NUMERIC(5,2),

    model_name VARCHAR(100),

    model_version VARCHAR(50),

    -- Store predicted probabilities
    buy_probability NUMERIC(5,4),
    hold_probability NUMERIC(5,4),
    sell_probability NUMERIC(5,4),

    explanation TEXT,

    CONSTRAINT fk_predictions_stock
        FOREIGN KEY (stock_id)
        REFERENCES stocks(id)
        ON DELETE CASCADE,

    CONSTRAINT recommendation_check
        CHECK (recommendation IN ('BUY', 'HOLD', 'SELL')),

    CONSTRAINT confidence_check
        CHECK (confidence >= 0 AND confidence <= 100)
);


-- =========================================
-- 5. MODEL PERFORMANCE TABLE
-- =========================================

CREATE TABLE model_performance (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER NOT NULL REFERENCES stocks(id),
    model_name VARCHAR(100) NOT NULL,
    threshold NUMERIC(5,4) NOT NULL,
    future_days INTEGER NOT NULL,
    train_records INTEGER,
    test_records INTEGER,

    accuracy NUMERIC(10,6),
    precision_score NUMERIC(10,6),
    recall_score NUMERIC(10,6),
    f1_score NUMERIC(10,6),
    roc_auc NUMERIC(10,6),

    cumulative_return NUMERIC(12,6),
    annualized_return NUMERIC(12,6),
    win_rate NUMERIC(10,6),
    sharpe_ratio NUMERIC(10,6),
    max_drawdown NUMERIC(10,6),
    total_trades INTEGER,

    model_path VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- =========================================
-- 6. USERS TABLE
-- =========================================

CREATE TABLE users (
    id SERIAL PRIMARY KEY,

    name VARCHAR(100) NOT NULL,

    email VARCHAR(150) NOT NULL UNIQUE,

    password_hash TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- =========================================
-- 7. WATCHLIST TABLE
-- =========================================

CREATE TABLE watchlist (
    id SERIAL PRIMARY KEY,

    user_id INTEGER NOT NULL,

    stock_id INTEGER NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_watchlist_user
        FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_watchlist_stock
        FOREIGN KEY (stock_id)
        REFERENCES stocks(id)
        ON DELETE CASCADE,

    CONSTRAINT unique_user_stock
        UNIQUE (user_id, stock_id)
);


CREATE INDEX idx_stock_prices_stock_date
ON stock_prices(stock_id, trading_date);

CREATE INDEX idx_indicators_stock_date
ON technical_indicators(stock_id, trading_date);

CREATE INDEX idx_predictions_stock_date
ON predictions(stock_id, prediction_date);

CREATE INDEX idx_stocks_symbol
ON stocks(symbol);

CREATE INDEX idx_watchlist_user
ON watchlist(user_id);

INSERT INTO stocks
(symbol, company_name, sector)
VALUES
('RELIANCE.NS', 'Reliance Industries Limited', 'Energy'),
('TCS.NS', 'Tata Consultancy Services Limited', 'Information Technology'),
('INFY.NS', 'Infosys Limited', 'Information Technology'),
('HDFCBANK.NS', 'HDFC Bank Limited', 'Banking'),
('ICICIBANK.NS', 'ICICI Bank Limited', 'Banking'),
('SBIN.NS', 'State Bank of India', 'Banking'),
('ITC.NS', 'ITC Limited', 'FMCG'),
('BHARTIARTL.NS', 'Bharti Airtel Limited', 'Telecommunication'),
('LT.NS', 'Larsen & Toubro Limited', 'Construction'),
('MARUTI.NS', 'Maruti Suzuki India Limited', 'Automobile');


-- this will store model results
