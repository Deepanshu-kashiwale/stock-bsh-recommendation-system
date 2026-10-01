import numpy as np


def calculate_backtest_metrics(
    actual_daily_returns,
    predicted_labels,
    label_encoder
):
    """
    ML strategy backtesting.

    BUY  -> Long position
    SELL -> Exit position
    HOLD -> Maintain previous position
    """

    actual_daily_returns = np.array(
        [float(x) for x in actual_daily_returns],
        dtype=float
    )

    predicted_labels = np.array(predicted_labels)

    predicted_classes = label_encoder.inverse_transform(
        predicted_labels
    )

    positions = []
    current_position = 0
    trade_count = 0

    for label in predicted_classes:

        if label == "BUY":

            if current_position == 0:
                trade_count += 1

            current_position = 1

        elif label == "SELL":

            if current_position == 1:
                trade_count += 1

            current_position = 0

        # HOLD = maintain previous position

        positions.append(current_position)

    positions = np.array(
        positions,
        dtype=float
    )

    strategy_returns = positions * actual_daily_returns

    strategy_returns = np.nan_to_num(
        strategy_returns,
        nan=0.0,
        posinf=0.0,
        neginf=0.0
    )

    # -----------------------------
    # Cumulative Return
    # -----------------------------

    equity_curve = np.cumprod(
        1 + strategy_returns
    )

    if len(equity_curve) > 0:
        cumulative_return = equity_curve[-1] - 1
    else:
        cumulative_return = 0.0

    # -----------------------------
    # Annualized Return
    # -----------------------------

    number_of_days = len(strategy_returns)

    if number_of_days > 0 and cumulative_return > -1:

        annualized_return = (
            (1 + cumulative_return)
            ** (252 / number_of_days)
        ) - 1

    else:
        annualized_return = 0.0

    # -----------------------------
    # Sharpe Ratio
    # -----------------------------

    if (
        len(strategy_returns) > 1
        and np.std(strategy_returns) != 0
    ):

        sharpe_ratio = (
            np.mean(strategy_returns)
            / np.std(strategy_returns)
        ) * np.sqrt(252)

    else:

        sharpe_ratio = 0.0

    # -----------------------------
    # Maximum Drawdown
    # -----------------------------

    if len(equity_curve) > 0:

        running_max = np.maximum.accumulate(
            equity_curve
        )

        drawdowns = (
            equity_curve - running_max
        ) / running_max

        max_drawdown = np.min(drawdowns)

    else:

        max_drawdown = 0.0

    # -----------------------------
    # Win Rate
    # -----------------------------

    active_returns = strategy_returns[
        positions == 1
    ]

    if len(active_returns) > 0:

        win_rate = np.mean(
            active_returns > 0
        )

    else:

        win_rate = 0.0

    return {
        "cumulative_return": float(cumulative_return),
        "annualized_return": float(annualized_return),
        "win_rate": float(win_rate),
        "sharpe_ratio": float(sharpe_ratio),
        "max_drawdown": float(max_drawdown),
        "total_trades": int(trade_count)
    }


def calculate_buy_and_hold_metrics(actual_daily_returns):
    """
    Buy & Hold benchmark.

    Assumes the investor buys at the beginning
    of the test period and holds throughout it.
    """

    actual_daily_returns = np.array(
        [float(x) for x in actual_daily_returns],
        dtype=float
    )

    actual_daily_returns = np.nan_to_num(
        actual_daily_returns,
        nan=0.0,
        posinf=0.0,
        neginf=0.0
    )

    # Buy and hold means position = 1 every day
    benchmark_returns = actual_daily_returns

    # -----------------------------
    # Equity Curve
    # -----------------------------

    equity_curve = np.cumprod(
        1 + benchmark_returns
    )

    if len(equity_curve) > 0:
        cumulative_return = equity_curve[-1] - 1
    else:
        cumulative_return = 0.0

    # -----------------------------
    # Annualized Return
    # -----------------------------

    number_of_days = len(benchmark_returns)

    if number_of_days > 0 and cumulative_return > -1:

        annualized_return = (
            (1 + cumulative_return)
            ** (252 / number_of_days)
        ) - 1

    else:

        annualized_return = 0.0

    # -----------------------------
    # Sharpe Ratio
    # -----------------------------

    if (
        len(benchmark_returns) > 1
        and np.std(benchmark_returns) != 0
    ):

        sharpe_ratio = (
            np.mean(benchmark_returns)
            / np.std(benchmark_returns)
        ) * np.sqrt(252)

    else:

        sharpe_ratio = 0.0

    # -----------------------------
    # Maximum Drawdown
    # -----------------------------

    if len(equity_curve) > 0:

        running_max = np.maximum.accumulate(
            equity_curve
        )

        drawdowns = (
            equity_curve - running_max
        ) / running_max

        max_drawdown = np.min(drawdowns)

    else:

        max_drawdown = 0.0

    # -----------------------------
    # Win Rate
    # -----------------------------

    if len(benchmark_returns) > 0:

        win_rate = np.mean(
            benchmark_returns > 0
        )

    else:

        win_rate = 0.0

    return {
        "cumulative_return": float(cumulative_return),
        "annualized_return": float(annualized_return),
        "win_rate": float(win_rate),
        "sharpe_ratio": float(sharpe_ratio),
        "max_drawdown": float(max_drawdown),
        "total_trades": 1
    }