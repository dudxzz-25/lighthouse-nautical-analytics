"""Item-to-item recommendation using a binary customer-product matrix."""

from pathlib import Path
import sys

import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


def recommend(
    data_dir: Path,
    reference_product: str = "Motor de Popa 1949",
    top_n: int = 5,
) -> pd.DataFrame:
    if not isinstance(top_n, int) or top_n < 1:
        raise ValueError("top_n deve ser inteiro positivo.")
    products = pd.read_csv(data_dir / "products.csv")
    variants = pd.read_csv(data_dir / "product_variants.csv")
    orders = pd.read_csv(data_dir / "orders.csv")
    items = pd.read_csv(data_dir / "order_items.csv")

    base = items.merge(
        orders[["id", "customer_id"]], left_on="order_id", right_on="id"
    ).merge(
        variants[["id", "product_id"]],
        left_on="product_variant_id",
        right_on="id",
        suffixes=("_order", "_variant"),
    )

    interactions = base[["customer_id", "product_id"]].drop_duplicates()
    interactions["purchased"] = 1

    matrix = interactions.pivot_table(
        index="customer_id",
        columns="product_id",
        values="purchased",
        aggfunc="max",
        fill_value=0,
    )

    similarities = pd.DataFrame(
        cosine_similarity(matrix.T), index=matrix.columns, columns=matrix.columns
    )

    candidates = products.loc[products["name"].str.strip() == reference_product, "id"]
    if len(candidates) != 1 or candidates.iloc[0] not in similarities.columns:
        raise ValueError("Produto de referência ausente, ambíguo ou sem compras registradas.")
    reference_id = candidates.iloc[0]

    ranking = (
        similarities[reference_id]
        .drop(reference_id)
        .reset_index()
        .rename(columns={reference_id: "similarity"})
        .merge(products[["id", "name"]], left_on="product_id", right_on="id")
        .sort_values(["similarity", "product_id"], ascending=[False, True])
        .head(top_n)
    )

    result = ranking[["product_id", "name", "similarity"]].copy()
    print(result.to_string(index=False))
    return result


if __name__ == "__main__":
    directory = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw")
    recommend(directory)
