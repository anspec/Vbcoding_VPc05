import database
from pprint import pprint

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

def main():

    db = database.Database("base.db")
    db.connect()
    pprint(search_movies_by_title_keyword(db, "lif"))
    db.disconnect()

if __name__ == "__main__":
    main()