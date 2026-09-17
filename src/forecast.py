"""Three-month moving-average demand forecast for Bússola de Bordo 702."""

from pathlib import Path
import sys

import pandas as pd
from sklearn.metrics import mean_absolute_error


def run_forecast(data_dir: Path, product_name: str = "Bússola de Bordo 702") -> pd.DataFrame:
    products = pd.read_csv(data_dir / "products.csv")
    variants = pd.read_csv(data_dir / "product_variants.csv")
    orders = pd.read_csv(data_dir / "orders.csv")
    items = pd.read_csv(data_dir / "order_items.csv")

    orders["placed_at"] = pd.to_datetime(orders["placed_at"])

    df = (
        items.merge(
            variants,
            left_on="product_variant_id",
            right_on="id",
            suffixes=("_item", "_variant"),
        )
        .merge(
            products,
            left_on="product_id",
            right_on="id",
            suffixes=("", "_product"),
        )
        .merge(
            orders[["id", "placed_at"]],
            left_on="order_id",
            right_on="id",
            suffixes=("", "_order"),
        )
    )

    df = df[df["name"].str.strip() == product_name].copy()
    df["month"] = df["placed_at"].dt.to_period("M").dt.to_timestamp()

    monthly_sales = df.groupby("month")["quantity"].sum().sort_index()
    months = pd.date_range(monthly_sales.index.min(), "2026-03-01", freq="MS")
    monthly_sales = monthly_sales.reindex(months, fill_value=0)

    test_dates = pd.to_datetime(["2026-01-01", "2026-02-01", "2026-03-01"])
    rows = []

    for date in test_dates:
        previous_months = pd.date_range(
            end=date - pd.offsets.MonthBegin(1), periods=3, freq="MS"
        )
        predicted = monthly_sales.loc[previous_months].mean()
        actual = monthly_sales.loc[date]
        rows.append(
            {
                "month": date.strftime("%Y-%m"),
                "predicted": round(float(predicted), 2),
                "actual": int(actual),
                "absolute_error": round(abs(float(actual - predicted)), 2),
            }
        )

    result = pd.DataFrame(rows)
    mae = mean_absolute_error(result["actual"], result["predicted"])
    print(result.to_string(index=False))
    print(f"Forecast total Q1/2026: {result['predicted'].sum():.2f}")
    print(f"MAE: {mae:.2f}")
    return result


if __name__ == "__main__":
    directory = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw")
    run_forecast(directory)
