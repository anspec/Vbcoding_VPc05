import csv
import logging
from pathlib import Path

from database import Database


def to_int(value: str) -> int | None:
    """Преобразует строку в целое число или возвращает None."""
    cleaned = (value or "").replace(",", "").strip()
    if not cleaned:
        return None
    return int(cleaned)


def to_float(value: str) -> float | None:
    """Преобразует строку в число с плавающей точкой или возвращает None."""
    cleaned = (value or "").strip()
    if not cleaned:
        return None
    return float(cleaned)


def import_imdb_csv_to_db(
    csv_path: str = "imdb_top_250.csv",
    db_path: str = "base.db",
) -> None:
    """Импортирует данные из CSV-файла IMDb Top 250 в SQLite-базу."""
    logger = logging.getLogger("import_imdb_csv")
    csv_file = Path(csv_path)

    if not csv_file.exists():
        logger.error("CSV-файл не найден: %s", csv_file)
        raise FileNotFoundError(f"Файл не найден: {csv_file}")

    db = Database(db_path)
    db.connect()

    try:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS imdb_top_250 (
                rank INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                year INTEGER,
                genre TEXT,
                duration TEXT,
                origin TEXT,
                director TEXT,
                imdb_rating REAL,
                rating_count INTEGER,
                imdb_link TEXT
            )
            """
        )
        db.execute("DELETE FROM imdb_top_250")

        insert_sql = """
            INSERT INTO imdb_top_250 (
                rank, title, year, genre, duration, origin,
                director, imdb_rating, rating_count, imdb_link
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        inserted = 0
        with csv_file.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                db.execute(
                    insert_sql,
                    (
                        to_int(row.get("", "")),
                        (row.get("Title") or "").strip(),
                        to_int(row.get("Year", "")),
                        (row.get("Genre") or "").strip(),
                        (row.get("Duration") or "").strip(),
                        (row.get("Origin") or "").strip(),
                        (row.get("Director") or "").strip(),
                        to_float(row.get("IMDB rating", "")),
                        to_int(row.get("Rating count", "")),
                        (row.get("IMDB link") or "").strip(),
                    ),
                )
                inserted += 1

        logger.info("Импорт завершен. Загружено записей: %s", inserted)
        print(f"Импорт завершен. Загружено записей: {inserted}")
    finally:
        db.disconnect()

def search_top_10_movies_after_2015(db):
    """
    Поиск Топ-10 фильмов после 2015 года по рейтингу.
    Возвращает список найденных фильмов в виде словарей.
    Аргумент db - экземпляр класса Database.
    """
    query = """
        SELECT * FROM imdb_top_250
        WHERE year > 2015
        ORDER BY imdb_rating DESC, rating_count DESC
        LIMIT 10
    """
    rows = db.fetchall(query)
    # Если rows - список кортежей, то нужно получить имена столбцов
    # Предполагаем, что db.fetchall возвращает список sqlite3.Row или словарей
    # Если нет - преобразуем сами
    if rows and not isinstance(rows[0], dict):
        columns = [desc[0] for desc in db.connection.execute("PRAGMA table_info(imdb_top_250)")]
        results = [dict(zip(columns, row)) for row in rows]
        return results
    return rows

def search_movies_by_title_keyword(db, keyword):
    """
    Поиск фильмов по слову в названии (нечувствительно к регистру).
    Возвращает список фильмов в виде словарей.
    Аргумент db - экземпляр класса Database.
    Аргумент keyword - слово или фраза для поиска в названии.
    """
    query = """
        SELECT * FROM imdb_top_250
        WHERE LOWER(title) LIKE ?
        ORDER BY year DESC, imdb_rating DESC
    """
    param = f"%{keyword.lower()}%"
    rows = db.fetchall(query, (param,))
    # Если rows - список кортежей, то нужно получить имена столбцов
    if rows and not isinstance(rows[0], dict):
        columns = [desc[0] for desc in db.connection.execute("PRAGMA table_info(imdb_top_250)")]
        results = [dict(zip(columns, row)) for row in rows]
        return results
    return rows



if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    import_imdb_csv_to_db()
