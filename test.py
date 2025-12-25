import pytest
import os
import sqlite3

# 1. Функция возвращающая длину строки
def get_string_length(s):
    return len(s)

# 2. Функция сохраняющая строку в файл
def save_string_to_file(content, file_path):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

# 3. Функции для работы с БД 
def save_strings_to_db(strings_list, db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS strings (id INTEGER PRIMARY KEY, content TEXT)")
    for s in strings_list:
        cursor.execute("INSERT INTO strings (content) VALUES (?)", (s,))
    conn.commit()
    conn.close()

def get_all_strings_from_db(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT content FROM strings")
    result = [row[0] for row in cursor.fetchall()]
    conn.close()
    return result


#Тесты с фикстурами 

# 1. Тесты на длину строки 
@pytest.mark.parametrize("text, expected", [
    ("", 0),
    ("hello", 5),
    ("привет мир", 10), 
    ("   ", 3),
    ("\n\t\r", 3),
    ("многострочная\nстрока с пробелами   ", 27),
])
def test_string_length(text, expected):
    assert get_string_length(text) == expected


# 2. Тесты на сохранение в файл (использую встроенную фикстуру tmp_path)
def test_save_to_file(tmp_path):
    # tmp_path — это временная папка, pytest сам её очистит
    file = tmp_path / "myfile.txt"
    
    content = "какой то текст\nс переносами и пробелами   "
    save_string_to_file(content, str(file))
    
    assert file.read_text(encoding="utf-8") == content

def test_save_empty_file(tmp_path):
    file = tmp_path / "empty.txt"
    save_string_to_file("", str(file))
    assert file.read_text() == ""

def test_save_in_subfolder(tmp_path):
    file = tmp_path / "папка" / "вложенная" / "file.txt"  # кириллица в пути по приколу
    save_string_to_file("работает", str(file))
    assert file.exists()


# 3. Фикстура для SQLite (новая чистая БД для каждого теста)
@pytest.fixture(scope="function")
def temp_db(tmp_path):
    db_file = tmp_path / "test.db"
    db_path = str(db_file)
    
    # создаёт пустую БД с таблицей
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE strings (id INTEGER PRIMARY KEY, content TEXT)")
    conn.commit()
    conn.close()
    
    yield db_path  # отдаём путь тесту
    
    # после теста файл удалится сам вместе с tmp_path, но на всякий
    if os.path.exists(db_path):
        os.remove(db_path)


def test_save_and_read_db(temp_db):
    data = ["первая строка", "", "   пробелы   ", "многострочка\nс кириллицей"]
    
    save_strings_to_db(data, temp_db)
    
    result = get_all_strings_from_db(temp_db)
    assert result == data


def test_db_clean_between_tests(temp_db):
    # в начале должно быть пусто
    assert get_all_strings_from_db(temp_db) == []
    
    # добавляем что-то
    save_strings_to_db(["временная запись"], temp_db)
    assert get_all_strings_from_db(temp_db) == ["временная запись"]
    
    # следующий тест увидит чистую БД благодаря фикстуре 


    