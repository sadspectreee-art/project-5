import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

from ai_coach import *
from models import *
from storage import *

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

BANNER = r"""
              ____  ____  _____ ____ _____ ____  _____      
             / ___||  _ \| ____/ ___|_   _|  _ \| ____|  
             \___ \| |_) |  _|| |     | | | |_) |  _|   
              ___) |  __/| |__| |___  | | |  _ <| |___  
             |____/|_|   |_____\____| |_| |_| \_\_____|  
                     [ Ф И Т Н Е С - К Л У Б ]
"""


def print_banner():
    print(f"\033[96m{BANNER}\033[0m")


def validate_username(username, users):
    cleaned = username.strip()
    if cleaned.lower() == ADMIN_USERNAME:
        return "Этот логин зарезервирован системой."
    if len(cleaned) < 3:
        return "Логин должен содержать минимум 3 символа."
    if cleaned in users:
        return "Этот логин уже занят. Выберите другой."
    return None



def register_user(users, trainers, storage): #регистрация клиента
    print("\033[96m\n--- Регистрация нового клиента ---\033[0m")
    username = input("\033[96mПридумайте логин (без пробелов, от 3 символов): \033[0m").strip()
    error = validate_username(username, users)
    if error:
        print(f"\033[91mОшибка: {error}\033[0m")
        return None


    password = input("\033[96mПридумайте пароль (минимум 4 символа): \033[0m").strip()
    if len(password) < 4:
        print("\033[91mОшибка: пароль должен содержать минимум 4 символа.\033[0m")
        return None

    new_user = User(username=username, password=password)
    users[username] = new_user
    storage.save_data(users, trainers)
    print(f"\033[96mАккаунт «{username}» создан и сохранён.\033[0m")
    return new_user


def login_or_register(users, trainers, storage):
    print_banner()
    while True:
        print("\033[96m\n===== ФИТНЕС-КЛУБ: ВХОД В ЛИЧНЫЙ КАБИНЕТ =====\033[0m")
        print("\033[96m1. Войти по логину и паролю\033[0m")
        print("\033[96m2. Зарегистрироваться\033[0m")
        print("\033[96m3. Выход из программы\033[0m")
        choice = input("\033[96mВыберите действие (1-3): \033[0m").strip()

        if choice == "1":
            username = input("\033[96mЛогин: \033[0m").strip()
            password = input("\033[96mПароль: \033[0m").strip()

            if username == ADMIN_USERNAME:
                if password == ADMIN_PASSWORD:
                    print("\033[92m\nВход выполнен: кабинет администратора.\033[0m")
                    return "ADMIN"
                print("\033[91mНеверный пароль администратора.\033[0m")
                continue

            user = users.get(username)
            if user is None:
                print("\033[91mПользователь с таким логином не найден.\033[0m")
                answer = input("\033[96mХотите зарегистрировать новый аккаунт? (д/н): \033[0m").strip().lower()
                if answer in ("д", "да"):
                    created = register_user(users, trainers, storage)
                    if created:
                        return created
            elif user.password == password:
                print(f"\033[92m\nС возвращением, {user.username}!\033[0m")
                return user
            else:
                print("\033[91mНеверный пароль.\033[0m")

        elif choice == "2":
            created = register_user(users, trainers, storage)
            if created:
                return created

        elif choice == "3":
            return None

        else:
            print("\033[91mВведите число от 1 до 3.\033[0m")


def print_user_details(username, user):
    print(f"\033[92m\n--- Профиль клиента: {username} ---\033[0m")
    print(f"\033[92mЗаписей на неделю: {len(user.bookings)}\033[0m")

    if user.bookings:
        for (idx,
             item) in enumerate(user.bookings, start=1):
            print(
                f"\033[92m  {idx}. {item['day']} — {item['trainer']} ({item['specialty']})\033[0m\n"
            )
    else:
        print("\033[92m  Нет записей.\033[0m")

    print(f"\033[92mПройдено курсов: {len(user.completed_courses)}\033[0m")
    if user.completed_courses:
        titles = [
            COURSES[cid]["title"]
            if cid in COURSES else f"Курс #{cid}"
            for cid in user.completed_courses
        ]
        print(f"\033[92m  Курсы: {', '.join(titles)}\033[0m")
    else:
        print("\033[92m  Нет пройденных курсов.\033[0m")

    print(f"\033[92mЗапросов к ИИ: {len(user.ai_history)}\033[0m")
    if user.ai_history:
        for idx, entry in enumerate(user.ai_history, start=1):
            print(f"\033[92m  {idx}. {entry}\033[0m")
    else:
        print("\033[92m  История пуста.\033[0m")


def show_all_users_admin(users):
    print("\033[92m\n--- Список всех зарегистрированных клиентов ---\033[0m")
    if not users:
        print("\033[92mПользователей пока нет.\033[0m")
        return

    for idx, (username, user) in enumerate(users.items(), start=1):
        days = []
        for b in user.bookings:
            days.append(b["day"])

        days_text = ", ".join(days) if days else "нет"
        print(
            f"\033[92m{idx}. {username} | записей: {len(user.bookings)} ({days_text}) | "
            f"курсов: {len(user.completed_courses)} | запросов к ИИ: {len(user.ai_history)}\033[0m"
        )


def inspect_user_admin(users):
    if not users:
        print("\033[92m\nПользователей пока нет.\033[0m")
        return

    show_all_users_admin(users)
    choice = input("\033[92m\nВведите логин или номер клиента для подробного просмотра: \033[0m").strip()
    if not choice:
        return

    usernames = list(users.keys())
    target_name = None

    try:
        num = int(choice)
        if 1 <= num <= len(usernames):
            target_name = usernames[num - 1]
    except ValueError:
        if choice in users:
            target_name = choice

    if target_name is None:
        print("\033[91mКлиент не найден.\033[0m")
        return

    print_user_details(target_name, users[target_name])


def add_trainer_admin(users, trainers, storage):
    print("\033[92m\n--- Добавление нового тренера ---\033[0m")
    print("\033[92mТекущие тренеры:\033[0m")
    for key, info in trainers.items():
        print(f"\033[92m  {key}. {info['name']} — {info['specialty']}\033[0m")

    name = input("\033[92m\nВведите имя нового тренера (Enter — отмена): \033[0m").strip()
    if not name:
        return

    for key in trainers:
        if trainers[key]["name"].lower() == name.lower():
            print(f"\033[91mТренер «{trainers[key]['name']}» уже есть в списке.\033[0m")
            return

    specialty = input("\033[92mВведите специализацию тренера (например, Бокс / Йога / Кардио): \033[0m").strip()
    if not specialty:
        print("\033[91mОшибка: специализация не может быть пустой.\033[0m")
        return

    numeric_keys = [int(k) for k in trainers.keys() if k.isdigit()]
    next_id = str(max(numeric_keys) + 1) if numeric_keys else "1"

    trainers[next_id] = {
        "name": name,
        "specialty": specialty,
    }
    storage.save_data(users, trainers)
    print(f"\033[92mТренер «{name}» ({specialty}) добавлен под номером {next_id} и сохранён.\033[0m")


def cancel_user_booking_admin(users, trainers, storage):
    print("\033[92m\n--- Отмена записи клиента ---\033[0m")
    users_with_bookings = [
        (username, user) for username, user in users.items() if user.bookings
    ]
    if not users_with_bookings:
        print("\033[92mАктивных записей ни у одного клиента нет.\033[0m")
        return

    for idx, (username, user) in enumerate(users_with_bookings, start=1):
        days = ", ".join(b.get("day", "") for b in user.bookings if b.get("day"))
        print(f"\033[92m{idx}. {username} — записей: {len(user.bookings)} ({days})\033[0m")

    choice = input("\033[92m\nВведите логин или номер клиента (Enter — отмена): \033[0m").strip()
    if not choice:
        return

    target_name = None
    if choice.isdigit():
        num = int(choice)
        if 1 <= num <= len(users_with_bookings):
            target_name = users_with_bookings[num - 1][0]
    elif choice in users:
        target_name = choice

    if target_name is None:
        print("\033[91mКлиент не найден.\033[0m")
        return

    target_user = users[target_name]
    if not target_user.bookings:
        print(f"\033[91mУ клиента «{target_name}» нет записей.\033[0m")
        return

    print(f"\033[92m\nЗаписи клиента «{target_name}»:\033[0m")
    for idx, item in enumerate(target_user.bookings, start=1):
        print(
            f"\033[92m  {idx}. {item.get('day')} — {item.get('trainer')} ({item.get('specialty')})\033[0m"
        )

    rec_choice = input("\033[92mВведите номер записи для отмены (Enter — отмена): \033[0m").strip()
    if not rec_choice:
        return

    try:
        rec_num = int(rec_choice)
    except ValueError:
        print("\033[91mВведите корректный номер записи.\033[0m")
        return

    if rec_num < 1 or rec_num > len(target_user.bookings):
        print("\033[91mЗаписи с таким номером нет.\033[0m")
        return

    removed = target_user.bookings.pop(rec_num - 1)
    storage.save_data(users, trainers)
    print(
        f"\033[92mЗапись клиента «{target_name}» на {removed.get('day')} "
        f"к тренеру {removed.get('trainer')} отменена. День снова свободен.\033[0m"
    )


def delete_user_admin(users, trainers, storage):
    if not users:
        print("\033[92m\nУдалять некого — список клиентов пуст.\033[0m")
        return

    usernames = list(users.keys())
    show_all_users_admin(users)
    choice = input("\033[92m\nВведите логин или номер клиента для удаления (Enter — отмена): \033[0m").strip()
    if not choice:
        return

    target_name = None
    if choice.isdigit():
        num = int(choice)
        if 1 <= num <= len(usernames):
            target_name = usernames[num - 1]
    elif choice in users:
        target_name = choice

    if target_name is None:
        print("\033[91mКлиент с таким логином/номером не найден.\033[0m")
        return

    confirm = input(f"\033[92mТочно удалить аккаунт «{target_name}» и все его данные? (д/н): \033[0m").strip().lower()
    if confirm not in ("д", "да", "y", "yes"):
        print("\033[92mУдаление отменено.\033[0m")
        return

    del users[target_name]
    storage.save_data(users, trainers)
    print(f"\033[92mАккаунт «{target_name}» удалён, расписание и users.json обновлены.\033[0m")


def admin_cabinet(users, trainers, storage):
    while True:
        print("\033[92m\n===== КАБИНЕТ АДМИНИСТРАТОРА (SPECTRE CLUB) =====\033[0m")
        print("\033[92m1. Посмотреть список всех пользователей\033[0m")
        print("\033[92m2. Подробно посмотреть данные пользователя\033[0m")
        print("\033[92m3. Добавить нового тренера\033[0m")
        print("\033[92m4. Отменить запись пользователя\033[0m")
        print("\033[92m5. Удалить пользователя\033[0m")
        print("\033[92m6. Выйти из кабинета администратора\033[0m")

        choice = input("\033[92mВыберите действие (1-6): \033[0m").strip()

        if choice == "1":
            show_all_users_admin(users)
        elif choice == "2":
            inspect_user_admin(users)
        elif choice == "3":
            add_trainer_admin(users, trainers, storage)
        elif choice == "4":
            cancel_user_booking_admin(users, trainers, storage)
        elif choice == "5":
            delete_user_admin(users, trainers, storage)
        elif choice == "6":
            print("\033[92mВыход из кабинета администратора.\033[0m")
            break
        else:
            print("\033[91mВведите число от 1 до 6.\033[0m")


def find_day_booking(day, users):
    for owner_name, owner_user in users.items():
        for item in owner_user.bookings:
            if item.get("day") == day:
                return {
                    "user": owner_name,
                    "trainer": item.get("trainer", ""),
                    "specialty": item.get("specialty", ""),
                }
    return None


def book_trainer(user, users, trainers, storage):
    print("\033[92m\n--- Запись к тренеру на неделю (общая база расписания) ---\033[0m")
    for idx, day in enumerate(DAYS_OF_WEEK, start=1):
        busy = find_day_booking(day, users)
        if busy:
            status = f"[ЗАНЯТО: {busy['user']} -> {busy['trainer']}]"
        else:
            status = "[Свободно]"
        print(f"\033[92m{idx}. {day} {status}\033[0m")

    try:
        day_num = int(input("\033[92mВыберите день недели (1-7): \033[0m").strip())
    except ValueError:
        print("\033[91mОшибка: нужно ввести число от 1 до 7.\033[0m")
        return

    if day_num < 1 or day_num > len(DAYS_OF_WEEK):
        print("\033[91mНеверный номер дня недели.\033[0m")
        return

    selected_day = DAYS_OF_WEEK[day_num - 1]
    existing = find_day_booking(selected_day, users)
    if existing is not None:
        print(
            f"\033[91mНа {selected_day} уже есть запись (клиент: {existing['user']}, "
            f"тренер: {existing['trainer']}). Выберите другой день.\033[0m"
        )
        return

    print("\033[92m\nДоступные тренеры:\033[0m")
    for key, info in trainers.items():
        print(f"\033[92m{key}. {info['name']} — {info['specialty']}\033[0m")

    trainer_choice = input(f"\033[92mВыберите тренера (1-{len(trainers)}): \033[0m").strip()
    trainer_info = trainers.get(trainer_choice)
    if trainer_info is None:
        print("\033[91mНеверный выбор тренера.\033[0m")
        return

    user.bookings.append(
        {
            "day": selected_day,
            "trainer": trainer_info["name"],
            "specialty": trainer_info["specialty"],
        }
    )
    storage.save_data(users, trainers)
    print(
        f"\033[92mВы записаны на {selected_day} к тренеру {trainer_info['name']} "
        f"({trainer_info['specialty']}).\033[0m"
    )


def show_and_cancel_bookings(user, users, trainers, storage):
    print(f"\033[92m\n--- Расписание на неделю ({user.username}) ---\033[0m")
    if not user.bookings:
        print("\033[92mУ вас пока нет записей на неделю.\033[0m")
        return

    for idx, item in enumerate(user.bookings, start=1):
        print(
            f"\033[92m{idx}. {item.get('day')} — {item.get('trainer')} ({item.get('specialty')})\033[0m"
        )

    cancel_ans = input("\033[92mХотите отменить запись? Введите номер или нажмите Enter: \033[0m").strip()
    if not cancel_ans:
        return

    try:
        num = int(cancel_ans)
    except ValueError:
        print("\033[91mВведите корректный номер записи.\033[0m")
        return

    if num < 1 or num > len(user.bookings):
        print("\033[91mЗаписи с таким номером нет.\033[0m")
        return

    removed = user.bookings.pop(num - 1)
    storage.save_data(users, trainers)
    print(f"\033[92mЗапись на {removed.get('day')} к тренеру {removed.get('trainer')} отменена. День снова свободен.\033[0m")


def browse_courses(user, users, trainers, storage):
    while True:
        print("\033[92m\n--- Онлайн-курсы и материалы ---\033[0m")
        for key, course in COURSES.items():
            mark = "[Пройден]" if key in user.completed_courses else "[Не пройден]"
            print(f"\033[92m{key}. {course['title']} {mark}\033[0m")
        print("\033[92m0. Назад в кабинет\033[0m")

        choice = input("\033[92mВыберите курс для чтения: \033[0m").strip()
        if choice == "0":
            break

        course = COURSES.get(choice)
        if course is None:
            print("\033[91mТакого курса нет.\033[0m")
            continue

        print(f"\033[92m\n=== {course['title']} ===\033[0m")
        print(f"\033[92m{course['summary']}\033[0m")

        if choice not in user.completed_courses:
            done = input("\033[92mОтметить курс как пройденный? (д/н): \033[0m").strip().lower()
            if done in ("д", "да", "y", "yes"):
                user.completed_courses.append(choice)
                storage.save_data(users, trainers)
                print("\033[92mКурс отмечен как пройденный.\033[0m")


def ask_ai_coach(user, users, trainers, storage, coach):
    print("\033[92m\n--- Консультация с ИИ-тренером ---\033[0m")
    question = input("\033[92mЗадайте вопрос (например, сколько отжиманий делать при весе 50 кг): \033[0m").strip()
    if not question:
        print("\033[91mВопрос не введён.\033[0m")
        return

    answer = coach.ask(question)
    print(f"\033[92m\nОтвет тренера:\n{answer}\033[0m")

    user.ai_history.append(f"Вопрос: {question} | Ответ: {answer}")
    storage.save_data(users, trainers)


def show_ai_history(user):
    print("\033[92m\n--- История ваших запросов к ИИ ---\033[0m")
    if not user.ai_history:
        print("\033[92mИстория запросов пока пуста.\033[0m")
        return
    for idx, entry in enumerate(user.ai_history, start=1):
        print(f"\033[92m{idx}. {entry}\033[0m")


def user_cabinet(user, users, trainers, storage, coach):
    while True:
        print(f"\033[92m\n===== ЛИЧНЫЙ КАБИНЕТ: {user.username} =====\033[0m")
        print("\033[92m1. Записаться к тренеру на день недели\033[0m")
        print("\033[92m2. Мои записи на неделю / отмена записи\033[0m")
        print("\033[92m3. Онлайн-курсы и книги\033[0m")
        print("\033[92m4. Спросить нейросеть / ИИ-тренера\033[0m")
        print("\033[92m5. История запросов к ИИ\033[0m")
        print("\033[92m6. Выйти из аккаунта\033[0m")

        choice = input("\033[92mВыберите пункт (1-6): \033[0m").strip()

        if choice == "1":
            book_trainer(user, users, trainers, storage)
        elif choice == "2":
            show_and_cancel_bookings(user, users, trainers, storage)
        elif choice == "3":
            browse_courses(user, users, trainers, storage)
        elif choice == "4":
            ask_ai_coach(user, users, trainers, storage, coach)
        elif choice == "5":
            show_ai_history(user)
        elif choice == "6":
            print(f"\033[92mВыход из аккаунта «{user.username}».\033[0m")
            break
        else:
            print("\033[91mВведите число от 1 до 6.\033[0m")


def main():
    storage = UserStorage("users.json")
    coach = AICoach(model_name="gemini-3.5-flash")

    while True:
        users, trainers = storage.load_data()
        session = login_or_register(users, trainers, storage)
        if session is None:
            print("\033[96mДо встречи на тренировках!\033[0m")
            break
        if session == "ADMIN":
            admin_cabinet(users, trainers, storage)
        else:
            user_cabinet(session, users, trainers, storage, coach)


if __name__ == "__main__":
    main()
