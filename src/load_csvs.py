"""Load all CSV files from a directory into matching PostgreSQL tables."""

import os
import re
import sys

import psycopg2


def db_config() -> dict[str, str]:
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise RuntimeError("Defina DB_PASSWORD no ambiente antes de executar a carga.")

    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "dbname": os.getenv("DB_NAME", "lh_nautical"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": password,
    }


def get_table_name(filename: str) -> str:
    name = os.path.splitext(filename)[0].lower()
    name = re.sub(r"\(\d+\)$", "", name)
    name = re.sub(r"[^a-z0-9_]+", "_", name)
    return name.strip("_")


def quote_identifier(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def load_csvs(csv_directory: str) -> None:
    csv_files = sorted(
        filename
        for filename in os.listdir(csv_directory)
        if filename.lower().endswith(".csv")
    )
    if not csv_files:
        raise ValueError("Nenhum arquivo CSV foi encontrado no diretório.")

    table_names = [get_table_name(filename) for filename in csv_files]
    if any(not name for name in table_names) or len(set(table_names)) != len(table_names):
        raise ValueError("Nomes de tabelas inválidos ou duplicados após normalização.")

    with psycopg2.connect(**db_config()) as connection:
        with connection.cursor() as cursor:
            for filename in csv_files:
                file_path = os.path.join(csv_directory, filename)
                table_name = get_table_name(filename)
                copy_command = f"""
                    COPY {quote_identifier(table_name)}
                    FROM STDIN
                    WITH (
                        FORMAT CSV,
                        HEADER TRUE,
                        DELIMITER ',',
                        ENCODING 'UTF8'
                    )
                """
                with open(file_path, "r", encoding="utf-8-sig") as csv_file:
                    cursor.copy_expert(copy_command, csv_file)
                print(f"Carregado: {filename} -> {table_name}")


if __name__ == "__main__":
    directory = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
    load_csvs(directory)
