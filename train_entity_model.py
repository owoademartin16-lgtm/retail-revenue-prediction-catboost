"""Train pooled CatBoost models for product- and store-level daily revenue.

Run once from this folder:
    python train_entity_model.py

Writes entity_model.joblib with one bundle per level:
    {"product": {"model", "features", "entities"}, "store": {...}}
"""
from __future__ import annotations

import datetime
from pathlib import Path

import joblib
import pandas as pd
from catboost import CatBoostRegressor

import forecast

BASE = Path(__file__).resolve().parent
DATA_PATH = BASE / "data" / "retail_sales_ml_apl.csv"
OUT_PATH = BASE / "entity_model.joblib"
MIN_SELLING_DAYS = 60
CAT_FEATURES = ["entity"]


def load_daily(df: pd.DataFrame, key_col: str) -> pd.DataFrame:
    daily = (
        df.groupby([key_col, "Transaction Date"], observed=True)["Revenue"]
        .sum()
        .rename("revenue")
        .reset_index()
    )
    counts = daily.groupby(key_col, observed=True).size()
    keep = counts[counts >= MIN_SELLING_DAYS].index
    return daily[daily[key_col].isin(keep)]


def build_frame(key_col: str, entity, series: pd.Series) -> pd.DataFrame:
    return forecast.entity_frame(str(entity), series)


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    df.columns = [c.strip() for c in df.columns]
    df = df.drop(columns=["Reason of Return"], errors="ignore")
    df["Transaction Date"] = pd.to_datetime(df["Transaction Date"], errors="coerce")
    df = df.dropna(subset=["Transaction Date"]).copy()
    for column in ["Sales Amount", "Cogs", "Qty Sold"]:
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0.0)
    df["Revenue"] = df["Sales Amount"]

    bundles = {}
    for level, key_col in [("product", "Product Description"), ("store", "Store")]:
        daily = load_daily(df, key_col)
        frames = []
        entities = []
        for entity, g in daily.groupby(key_col, observed=True):
            series = (
                g.set_index("Transaction Date")["revenue"]
                .sort_index()
                .reindex(
                    pd.date_range(daily["Transaction Date"].min(), daily["Transaction Date"].max(), freq="D"),
                    fill_value=0.0,
                )
            )
            frames.append(build_frame(key_col, entity, series))
            entities.append(str(entity))
        train = pd.concat(frames, ignore_index=True)
        model = CatBoostRegressor(
            iterations=500,
            depth=6,
            learning_rate=0.06,
            loss_function="RMSE",
            cat_features=CAT_FEATURES,
            verbose=100,
            random_seed=42,
        )
        model.fit(train[forecast.ENTITY_FEATURES], train["revenue"])
        bundles[level] = {
            "model": model,
            "features": forecast.ENTITY_FEATURES,
            "entities": sorted(entities),
            "key_col": key_col,
        }
        print(f"{level}: {len(entities)} entities, {len(train)} rows")

    joblib.dump(bundles, OUT_PATH)
    print(f"saved {OUT_PATH}")


if __name__ == "__main__":
    main()
