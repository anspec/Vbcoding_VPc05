from database import Database

# Укажите путь к файлу базы данных
db_path = 'base.db'

# Создаём новый объект базы данных
db = Database(db_path)

# Подключаемся к базе данных
db.connect()

# Создаём тестовую таблицу
create_table_sql = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER
)
"""
db.execute(create_table_sql)

# Вставляем новые данные
insert_sql = "INSERT INTO users (name, age) VALUES (?, ?)"
db.execute(insert_sql, ("Alice", 30))
db.execute(insert_sql, ("Bob", 25))

# Читаем данные
select_sql = "SELECT * FROM users"
users = db.fetchall(select_sql)
print('Users after insert:\n', users)

# Обновляем данные
update_sql = "UPDATE users SET age = ? WHERE name = ?"
db.execute(update_sql, (31, "Alice"))

# Читаем данные после обновления
users = db.fetchall(select_sql)
print('Users after update:\n', users)

# Удаляем данные
delete_sql = "DELETE FROM users WHERE name = ?"
db.execute(delete_sql, ("Bob",))

# Читаем данные после удаления
users = db.fetchall(select_sql)
print('Users after delete:\n', users)

# Добавляем шаблон представления (view template)
template_name = "users_older_than_min_age"
sample_sql = "SELECT * FROM users WHERE age > {min_age}"
db.add_view_template(
    template_name,
    sample_sql,
    {'min_age': 'Минимальный возраст'}
)

# Получаем список шаблонов представлений
templates = db.get_view_templates()
print('View templates:\n', templates)

# Формируем SQL-запрос на основе шаблона и значений параметров
rendered_sql = db.render_view(template_name, {'min_age': 25})
print('Rendered SQL from view template:\n', rendered_sql)
result = db.fetchall(rendered_sql)
print('Users older than 25:\n', result)

# Закрываем соединение с базой данных
db.disconnect()