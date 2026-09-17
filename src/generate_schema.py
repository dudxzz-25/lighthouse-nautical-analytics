"""Generate a PostgreSQL schema by inferring column types from CSV files."""

import csv
import os
import re
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation

TEXT_HINTS = (
    "cpf",
    "cnpj",
    "tax_id",
    "postal_code",
    "barcode",
    "ncm_code",
    "access_key",
    "phone",
    "sku",
    "number",
    "series",
    "uri",
)


def normalize_table_name(filename: str) -> str:
    name = os.path.splitext(filename)[0].lower()
    name = re.sub(r"\(\d+\)$", "", name)
    name = re.sub(r"[^a-z0-9_]+", "_", name)
    return name.strip("_")


def quote_identifier(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def is_boolean(value: str) -> bool:
    return value.upper() in {"TRUE", "FALSE"}


def is_integer(value: str) -> bool:
    try:
        int(value)
        return "." not in value and "," not in value
    except ValueError:
        return False


def is_numeric(value: str) -> bool:
    try:
        Decimal(value)
        return True
    except (InvalidOperation, ValueError):
        return False


def is_date(value: str) -> bool:
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_timestamp(value: str) -> bool:
    try:
        datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        return True
    except ValueError:
        return False


def should_be_text(column_name: str, values: list[str]) -> bool:
    name = column_name.lower()

    if any(hint in name for hint in TEXT_HINTS):
        return True

    if name == "id" or name.endswith("_id"):
        return False

    if any(value.isdigit() and len(value) > 18 for value in values):
        return True

    if any(len(value) > 1 and value.startswith("0") and value.isdigit() for value in values):
        return True

    return False


def infer_postgresql_type(column_name: str, values: list[str]) -> str:
    non_empty = [v.strip() for v in values if v is not None and v.strip() != ""]

    if not non_empty:
        return "TEXT"
    if should_be_text(column_name, non_empty):
        return "TEXT"
    if all(is_boolean(v) for v in non_empty):
        return "BOOLEAN"
    if all(is_integer(v) for v in non_empty):
        return "BIGINT"
    if all(is_numeric(v) for v in non_empty):
        return "NUMERIC"
    if all(is_date(v) for v in non_empty):
        return "DATE"
    if all(is_timestamp(v) for v in non_empty):
        return "TIMESTAMP"
    return "TEXT"


def read_csv_structure(file_path: str) -> list[tuple[str, str]]:
    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            return []

        values_by_column = {column: [] for column in reader.fieldnames}
        for row in reader:
            for column in reader.fieldnames:
                values_by_column[column].append(row.get(column, ""))

    return [
        (column, infer_postgresql_type(column, values_by_column[column]))
        for column in reader.fieldnames
    ]


def generate_create_table(table_name: str, columns: list[tuple[str, str]]) -> str:
    lines = [
        f"    {quote_identifier(column_name)} {data_type}"
        for column_name, data_type in columns
    ]
    return (
        f"CREATE TABLE IF NOT EXISTS {quote_identifier(table_name)} (\n"
        + ",\n".join(lines)
        + "\n);"
    )


def generate_schema(input_directory: str, output_file: str) -> None:
    csv_files = sorted(
        filename
        for filename in os.listdir(input_directory)
        if filename.lower().endswith(".csv")
    )

    if not csv_files:
        raise ValueError("Nenhum arquivo CSV foi encontrado no diretório informado.")

    statements = []
    for filename in csv_files:
        file_path = os.path.join(input_directory, filename)
        table_name = normalize_table_name(filename)
        columns = read_csv_structure(file_path)
        if columns:
            statements.append(generate_create_table(table_name, columns))

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("-- Schema gerado automaticamente a partir dos arquivos CSV\n")
        file.write("-- Banco de destino: PostgreSQL\n\n")
        file.write("\n\n".join(statements))
        file.write("\n")

    print(f"schema.sql gerado com sucesso: {len(statements)} tabelas.")


if __name__ == "__main__":
    input_directory = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "sql/02_schema.sql"
    generate_schema(input_directory, output_file)
