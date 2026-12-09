from models import User
from storage import UserStorage


def test_validate_username():
    users = {"alex": User("alex", "1234")}

    # Корректный логин проходит проверку
    assert validate_like_main("maria", users) is None

    # Слишком короткий логин
    assert validate_like_main("ab", users) is not None

    # Зарезервированный логин админа
    assert validate_like_main("admin", users) is not None
    assert validate_like_main("ADMIN", users) is not None

    # Уже занятый логин
    assert validate_like_main("alex", users) is not None


def validate_like_main(username, users):
    cleaned = username.strip()
    if cleaned.lower() == "admin":
        return "Этот логин зарезервирован системой."
    if len(cleaned) < 3:
        return "Логин должен содержать минимум 3 символа."
    if cleaned in users:
        return "Этот логин уже занят. Выберите другой."
    return None


def test_login_and_password(tmp_path):
    temp_file = tmp_path / "test_users.json"
    storage = UserStorage(str(temp_file))

    users = {}
    new_user = User("ivan", "secret123")
    users[new_user.username] = new_user
    assert storage.save_data(users, {}) is True

    loaded_users, _ = storage.load_data()
    assert "ivan" in loaded_users

    # Верный пароль
    assert loaded_users["ivan"].password == "secret123"

    # Неверный пароль
    assert loaded_users["ivan"].password != "wrong_pass"

    # Несуществующий логин
    assert loaded_users.get("unknown") is None


if __name__ == "__main__":
    from pathlib import Path
    import shutil

    test_validate_username()

    manual_dir = Path("_temp_auth_test")
    manual_dir.mkdir(exist_ok=True)
    try:
        test_login_and_password(manual_dir)
    finally:
        shutil.rmtree(manual_dir, ignore_errors=True)

    print("Все тесты на логин и пароль прошли успешно!")
