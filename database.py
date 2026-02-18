import sqlite3
import logging


class Database:
    """Класс для управления подключением к SQLite3 базе данных."""

    def __init__(self, db_path: str) -> None:
        """Инициализирует объект базы данных.

        Args:
            db_path: Путь к файлу SQLite3 базы данных.
        """
        self.db_path = db_path
        self.connection: sqlite3.Connection | None = None
        self.logger = logging.getLogger(self.__class__.__name__)
        self.view_templates = []

    def __enter__(self) -> "Database":
        """Открывает подключение при входе в контекстный менеджер."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Закрывает подключение при выходе из контекстного менеджера."""
        self.disconnect()

    def connect(self) -> sqlite3.Connection:
        """Подключается к SQLite3 базе данных.

        Returns:
            Активное подключение к базе данных.
        """
        if self.connection is not None:
            self.logger.warning(
                "Попытка повторного подключения: соединение уже активно (%s).",
                self.db_path,
            )
            return self.connection

        self.logger.info("Подключение к базе данных: %s", self.db_path)
        self.connection = sqlite3.connect(self.db_path)
        self.logger.info("Подключение успешно установлено.")
        return self.connection

    def disconnect(self) -> None:
        """Отключается от SQLite3 базы данных."""
        if self.connection is None:
            self.logger.warning("Отключение пропущено: активного соединения нет.")
            return

    def create_table(self, table_name: str, schema: str) -> None:
        """
        Создает таблицу в базе данных.

        Args:
            table_name: Имя таблицы.
            schema: SQL-строка определения столбцов, например: "id INTEGER PRIMARY KEY, name TEXT"
        """
        if self.connection is None:
            self.logger.error("Нет подключения к базе данных для создания таблицы.")
            raise RuntimeError("Database not connected")

        try:
            cursor = self.connection.cursor()
            query = f"CREATE TABLE IF NOT EXISTS {table_name} ({schema})"
            self.logger.info("Создание таблицы: %s. Схема: %s", table_name, schema)
            cursor.execute(query)
            self.connection.commit()
            self.logger.info("Таблица '%s' успешно создана.", table_name)
        except sqlite3.Error as e:
            self.logger.error("Ошибка при создании таблицы '%s': %s", table_name, e)
            raise

    def drop_table(self, table_name: str) -> None:
        """
        Удаляет таблицу из базы данных.

        Args:
            table_name: Имя таблицы для удаления.
        """
        if self.connection is None:
            self.logger.error("Нет подключения к базе данных для удаления таблицы.")
            raise RuntimeError("Database not connected")

        try:
            cursor = self.connection.cursor()
            query = f"DROP TABLE IF EXISTS {table_name}"
            self.logger.info("Удаление таблицы: %s", table_name)
            cursor.execute(query)
            self.connection.commit()
            self.logger.info("Таблица '%s' успешно удалена.", table_name)
        except sqlite3.Error as e:
            self.logger.error("Ошибка при удалении таблицы '%s': %s", table_name, e)
            raise
            # INSERT_YOUR_CODE
    def execute(self, sql: str, params: tuple = ()) -> None:
        """
        Выполняет SQL-запрос к базе данных (INSERT, UPDATE, DELETE и др.).

        Args:
            sql: SQL-запрос, поддерживаются параметры (?).
            params: Параметры для SQL-запроса в виде кортежа.

        Пример:
            db.execute("INSERT INTO users (name, age) VALUES (?, ?)", ("Alice", 30))
        """
        if self.connection is None:
            self.logger.error("Нет подключения к базе данных для выполнения запроса.")
            raise RuntimeError("Database not connected")
        try:
            cursor = self.connection.cursor()
            self.logger.info("Выполнение запроса: %s; Параметры: %s", sql, params)
            cursor.execute(sql, params)
            self.connection.commit()
        except sqlite3.Error as e:
            self.logger.error("Ошибка при выполнении запроса '%s': %s", sql, e)
            raise

    def find_record(self, table_name: str, key_fields: dict) -> dict | None:
        """
        Ищет запись по набору значений ключевых полей.

        Args:
            table_name: Имя таблицы.
            key_fields: Словарь ключевых полей для поиска (имя: значение).

        Returns:
            Словарь с найденной записью либо None.
        """
        if self.connection is None:
            self.logger.error("Нет подключения к базе данных для поиска записи.")
            raise RuntimeError("Database not connected")
        try:
            where_clause = ' AND '.join([f"{k}=?" for k in key_fields])
            query = f"SELECT * FROM {table_name} WHERE {where_clause} LIMIT 1"
            cursor = self.connection.cursor()
            cursor.execute(query, tuple(key_fields.values()))
            row = cursor.fetchone()
            if row is None:
                self.logger.info("Запись не найдена в '%s' по ключу: %s", table_name, key_fields)
                return None
            columns = [column[0] for column in cursor.description]
            result = dict(zip(columns, row))
            self.logger.info("Найдена запись в '%s': %s", table_name, result)
            return result
        except sqlite3.Error as e:
            self.logger.error("Ошибка при поиске записи в '%s': %s", table_name, e)
            raise

    def update_record(self, table_name: str, key_fields: dict, update_fields: dict) -> None:
        """
        Изменяет значения полей в записи, определяемой набором ключевых полей.

        Args:
            table_name: Имя таблицы.
            key_fields: Словарь ключевых полей.
            update_fields: Словарь обновляемых полей.
        """
        if self.connection is None:
            self.logger.error("Нет подключения к базе данных для обновления записи.")
            raise RuntimeError("Database not connected")
        try:
            set_clause = ', '.join([f"{k}=?" for k in update_fields])
            where_clause = ' AND '.join([f"{k}=?" for k in key_fields])
            query = f"UPDATE {table_name} SET {set_clause} WHERE {where_clause}"
            params = tuple(update_fields.values()) + tuple(key_fields.values())
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            self.logger.info(
                "Запись обновлена в '%s': ключи=%s, новые значения=%s",
                table_name, key_fields, update_fields
            )
        except sqlite3.Error as e:
            self.logger.error("Ошибка при обновлении записи в '%s': %s", table_name, e)
            raise

    def delete_record(self, table_name: str, key_fields: dict) -> None:
        """
        Удаляет запись, определяемую набором значений ключевых полей.

        Args:
            table_name: Имя таблицы.
            key_fields: Словарь ключевых полей для идентификации записи.
        """
        if self.connection is None:
            self.logger.error("Нет подключения к базе данных для удаления записи.")
            raise RuntimeError("Database not connected")
        try:
            where_clause = ' AND '.join([f"{k}=?" for k in key_fields])
            query = f"DELETE FROM {table_name} WHERE {where_clause}"
            cursor = self.connection.cursor()
            cursor.execute(query, tuple(key_fields.values()))
            self.connection.commit()
            self.logger.info("Запись удалена из '%s' по ключу: %s", table_name, key_fields)
        except sqlite3.Error as e:
            self.logger.error("Ошибка при удалении записи из '%s': %s", table_name, e)
            raise
            # INSERT_YOUR_CODE

    def template(self,name):
        # Ищем словарь с ключом 'name', равным переданному значению
        for item in self.view_templates:
            if item.get('name') == name:
                return item
        # Если не нашли, возвращаем None
        return None

    def del_view_template(self,name):
        # Ищем словарь с ключом 'name', равным переданному значению
        for item in self.view_templates:
            if item.get('name') == name:
                self.view_templates.remove(item)

    def add_view_template(self, name_template:str, sql_text: str, param_descriptions: dict) -> None:
        """
        При отсутствии щаблона с именем name_template добавляет шаблон представления с описаниями параметров в список шаблонов.

        Args:
            name_template: Имя шаблона.
            sql_text: Текст SQL-запроса, определяющего представление.
            param_descriptions: Словарь описаний параметров запроса.
        """
        if self.template(name_template) is None:
            self.view_templates.append({
                'name': name_template,
                'sql': sql_text,
                'params': param_descriptions
            })

    def change_view_template(self, name_template:str, sql_text: str, param_descriptions: dict) -> None:
        """
        При наличии щаблона с именем name_template меняет у него sql_text и описания параметров.

        Args:
            name_template: Имя шаблона.
            sql_text: Текст SQL-запроса, определяющего представление.
            param_descriptions: Словарь описаний параметров запроса.
        """
        for item in self.view_templates:
            if item.get('name') == name:
                item['sql'] = sql_text
                item['params'] = param_descriptions
                return item
        # Если не нашли, возвращаем None
        return None

    def get_view_templates(self) -> list:
        """
        Возвращает список шаблонов представлений с описаниями параметров.

        Returns:
            Список шаблонов (dict с ключами 'name', 'sql' и 'params')
        """
        return self.view_templates

    def render_view(self, name_template: str, param_values: dict) -> str:
        """
        Формирует SQL-представление на основе имени шаблона и значений параметров.

        Args:
            name_template: Имя шаблона в списке.
            param_values: Значения параметров для подстановки в SQL.

        Returns:
            Строка SQL-запроса с подставленными значениями параметров.
        """
        item = self.template(name_template)
        if item is None:
            raise IndexError(f"Нет шаблона представления с именем {name_template}")
        else:
            sql = item['sql']
            try:
                rendered_sql = sql.format(**param_values)
            except KeyError as e:
                raise ValueError(f'Отсутствует значение для параметра: {e}')
            return rendered_sql

    def fetchall(self, sql: str, params: tuple = ()) -> list:
        """
        Выполняет SQL-запрос и возвращает все найденные записи.

        Args:
            sql: SQL-запрос с поддержкой параметров (?).
            params: Кортеж параметров для запроса.

        Returns:
            Список кортежей с результатами.
        """
        if self.connection is None:
            self.logger.error("Нет подключения к базе данных для fetchall.")
            raise RuntimeError("Database not connected")
        try:
            cursor = self.connection.cursor()
            self.logger.info("Выполнение fetchall: %s; Параметры: %s", sql, params)
            cursor.execute(sql, params)
            records = cursor.fetchall()
            return records
        except sqlite3.Error as e:
            self.logger.error("Ошибка при fetchall '%s': %s", sql, e)
            raise

    def fetchone(self, sql: str, params: tuple = ()) -> tuple | None:
        """
        Выполняет SQL-запрос и возвращает первую найденную запись.

        Args:
            sql: SQL-запрос с поддержкой параметров (?).
            params: Кортеж параметров для запроса.

        Returns:
            Кортеж с первой найденной записью или None.
        """
        if self.connection is None:
            self.logger.error("Нет подключения к базе данных для fetchone.")
            raise RuntimeError("Database not connected")
        try:
            cursor = self.connection.cursor()
            self.logger.info("Выполнение fetchone: %s; Параметры: %s", sql, params)
            cursor.execute(sql, params)
            record = cursor.fetchone()
            return record
        except sqlite3.Error as e:
            self.logger.error("Ошибка при fetchone '%s': %s", sql, e)
            raise

 


