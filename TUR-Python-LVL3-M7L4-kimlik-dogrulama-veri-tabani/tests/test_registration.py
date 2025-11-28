import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

# --- Yardımcı sayaç (her testte farklı kullanıcı oluşturmak için) ---
user_counter = 0
def unique_user(prefix="user"):
    global user_counter
    user_counter += 1
    return f"{prefix}{user_counter}"

@pytest.fixture(scope="module")
def setup_database():
    """Testlerden önce veritabanını oluşturur ve testlerden sonra siler."""
    create_db()
    yield
    try:
        os.remove("users.db")
    except PermissionError:
        pass


@pytest.fixture
def connection():
    """Her test için ayrı DB bağlantısı."""
    conn = sqlite3.connect("users.db")
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Veritabanı ve tablo oluşturma testi."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    exists = cursor.fetchone()
    assert exists is not None


def test_add_new_user(setup_database, connection):
    """Yeni kullanıcı ekleme testi (her seferinde benzersiz isim)."""
    username = unique_user("new")
    add_user(username, f"{username}@example.com", "pw123")
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    assert cursor.fetchone() is not None


def test_add_existing_user(setup_database):
    """Aynı kullanıcı adını tekrar eklemeyi engelleme testi."""
    username = unique_user("dup")
    add_user(username, f"{username}@a.com", "pw1")
    result = add_user(username, f"{username}@b.com", "pw2")
    assert result is False  # koduna uygun şekilde


def test_authenticate_valid_user(setup_database):
    """Geçerli kullanıcı doğrulama testi."""
    username = unique_user("auth")
    add_user(username, f"{username}@mail.com", "12345")
    result = authenticate_user(username, "12345")
    assert result is True


def test_authenticate_wrong_password(setup_database):
    """Yanlış şifre test."""
    username = unique_user("wrongpw")
    add_user(username, f"{username}@mail.com", "abc")
    result = authenticate_user(username, "zzz")
    assert result is False


def test_authenticate_nonexistent_user(setup_database):
    """Olmayan kullanıcı testi."""
    username = unique_user("ghost")
    result = authenticate_user(username, "pw")
    assert result is False


def test_display_users_output(capsys, setup_database):
    """display_users çıktısının doğru yazılması testi."""
    username = unique_user("disp")
    email = f"{username}@mail.com"
    add_user(username, email, "pw")

    display_users()
    output = capsys.readouterr().out

    assert username in output
    assert email in output
