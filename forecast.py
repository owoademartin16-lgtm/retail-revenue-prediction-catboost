"""Helpers for the saved CatBoost daily sales model."""
from __future__ import annotations

import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent / "Business Sales.joblib"
ENTITY_MODEL_PATH = Path(__file__).resolve().parent / "entity_model.joblib"
REFERENCE_START_DATE = datetime.date(2025, 7, 1)
DATA_START_DATE = datetime.date(2025, 6, 1)

QUIET_BELOW = 17975.62
PEAK_ABOVE = 36475.40
TYPICAL_DAY = 32153.71

ENTITY_FEATURES = [
    "entity",
    "time_index",
    "Month",
    "Day",
    "DayOfWeek",
    "IsWeekend",
    "is_q4",
    "is_month_start",
    "is_month_end",
    "lag_1d",
    "lag_7d",
    "lag_14d",
    "lag_30d",
    "rolling_mean_7d",
    "rolling_mean_30d",
]


def load_assets():
    artifacts = joblib.load(MODEL_PATH)
    return artifacts["model"], list(artifacts["features"])


def build_input_df(
    selected_date: datetime.date,
    lag_1d: float,
    lag_7d: float,
    lag_14d: float,
    lag_30d: float,
    rolling_mean_7d: float,
    rolling_mean_30d: float,
    features: list[str],
) -> pd.DataFrame:
    weekday = selected_date.weekday()
    row = {
        "time_index": max(0, (selected_date - REFERENCE_START_DATE).days),
        "Month": selected_date.month,
        "Day": selected_date.day,
        "DayOfWeek": weekday,
        "IsWeekend": 1 if weekday >= 5 else 0,
        "is_q4": 1 if selected_date.month in (10, 11, 12) else 0,
        "is_month_start": 1 if selected_date.day <= 3 else 0,
        "is_month_end": 1 if selected_date.day >= 28 else 0,
        "lag_1d": float(lag_1d),
        "lag_7d": float(lag_7d),
        "lag_14d": float(lag_14d),
        "lag_30d": float(lag_30d),
        "rolling_mean_7d": float(rolling_mean_7d),
        "rolling_mean_30d": float(rolling_mean_30d),
    }
    return pd.DataFrame([[row[f] for f in features]], columns=features)


def predict_sales(model, input_df: pd.DataFrame) -> float:
    return max(0.0, float(model.predict(input_df)[0]))


def demand_band(prediction: float) -> str:
    if prediction < QUIET_BELOW:
        return "Quiet Day"
    if prediction <= PEAK_ABOVE:
        return "Steady Day"
    return "Peak Day"


def band_class(band: str) -> str:
    return {
        "quiet day": "quiet",
        "steady day": "steady",
        "peak day": "peak",
    }.get(str(band).lower(), "steady")


# ---------------------------------------------------------------------------
# Entity-level (product / store) forecasting
# ---------------------------------------------------------------------------
def entity_history(df: pd.DataFrame, key_col: str, entity) -> pd.Series:
    """Continuous daily revenue series for one entity, zero-filled."""
    daily = (
        df[df[key_col] == entity]
        .groupby("Transaction Date")["Revenue"]
        .sum()
        .sort_index()
    )
    if daily.empty:
        return pd.Series(dtype=float)
    full = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
    return daily.reindex(full, fill_value=0.0)


def _calendar_row(entity: str, day: pd.Timestamp, hist: pd.Series) -> dict:
    prev = day - pd.Timedelta(days=1)
    weekday = day.weekday()
    tail = hist.loc[:prev]
    return {
        "entity": entity,
        "time_index": (day.normalize() - pd.Timestamp(DATA_START_DATE)).days,
        "Month": int(day.month),
        "Day": int(day.day),
        "DayOfWeek": int(weekday),
        "IsWeekend": 1 if weekday >= 5 else 0,
        "is_q4": 1 if day.month in (10, 11, 12) else 0,
        "is_month_start": 1 if day.day <= 3 else 0,
        "is_month_end": 1 if day.day >= 28 else 0,
        "lag_1d": float(hist.get(prev, 0.0)),
        "lag_7d": float(hist.get(prev - pd.Timedelta(days=6), 0.0)),
        "lag_14d": float(hist.get(prev - pd.Timedelta(days=13), 0.0)),
        "lag_30d": float(hist.get(prev - pd.Timedelta(days=29), 0.0)),
        "rolling_mean_7d": float(tail.tail(7).mean()) if len(tail) else 0.0,
        "rolling_mean_30d": float(tail.tail(30).mean()) if len(tail) else 0.0,
    }


def entity_frame(entity: str, series: pd.Series) -> pd.DataFrame:
    """Feature frame with a 'revenue' target for one entity's daily series.

    Vectorized equivalent of _calendar_row: lag_kd is the revenue k days
    before, rolling means cover the 7/30 days before the current day.
    """
    s = series.sort_index().astype(float)
    idx = s.index
    df = pd.DataFrame(index=idx)
    df["entity"] = str(entity)
    df["time_index"] = (idx.normalize() - pd.Timestamp(DATA_START_DATE)).days.astype(int)
    df["Month"] = idx.month.astype(int)
    df["Day"] = idx.day.astype(int)
    df["DayOfWeek"] = idx.dayofweek.astype(int)
    df["IsWeekend"] = (df["DayOfWeek"] >= 5).astype(int)
    df["is_q4"] = idx.month.isin([10, 11, 12]).astype(int)
    df["is_month_start"] = (idx.day <= 3).astype(int)
    df["is_month_end"] = (idx.day >= 28).astype(int)
    df["lag_1d"] = s.shift(1)
    df["lag_7d"] = s.shift(7)
    df["lag_14d"] = s.shift(14)
    df["lag_30d"] = s.shift(30)
    df["rolling_mean_7d"] = s.shift(1).rolling(7, min_periods=1).mean()
    df["rolling_mean_30d"] = s.shift(1).rolling(30, min_periods=1).mean()
    df["revenue"] = s
    feature_cols = [c for c in ENTITY_FEATURES if c != "entity"]
    return df.dropna(subset=feature_cols).reset_index(drop=True)


def forecast_entity_horizon(
    bundle: dict,
    entity,
    hist: pd.Series,
    start_date,
    horizon: int,
) -> tuple[list, list[float]]:
    """Recursive multi-day forecast for one entity."""
    model = bundle["model"]
    features = bundle["features"]
    hist = hist.sort_index()
    preds: list[float] = []
    days = pd.date_range(pd.Timestamp(start_date), periods=horizon, freq="D")
    for i, day in enumerate(days):
        ext = hist
        if preds:
            ext = pd.concat(
                [hist, pd.Series(preds, index=days[:i])]
            ).sort_index()
        row = _calendar_row(str(entity), day, ext)
        x = pd.DataFrame([[row[f] for f in features]], columns=features)
        preds.append(max(0.0, float(model.predict(x)[0])))
    return list(days), preds
