import json
import os
from models import TRAINERS, User


class UserStorage:
    def __init__(self, filename="users.json"):
        self.filepath = filename

    def load_data(self):
        trainers = dict(TRAINERS)
        if not os.path.exists(self.filepath):
            return {}, trainers

        with open(self.filepath, "r", encoding="utf-8") as file:
            raw_data = json.load(file)

        if not isinstance(raw_data, dict):
            return {}, trainers

        saved_trainers = raw_data.get("trainers")
        if isinstance(saved_trainers, dict) and saved_trainers:
            trainers = saved_trainers

        users = {}
        for username, user_data in raw_data.items():
            if username in ("schedule", "trainers"):
                continue
            if isinstance(user_data, dict):
                users[username] = User.from_dict(username, user_data)
        return users, trainers

    def save_data(self, users, trainers):
        schedule = {}
        for username, user in users.items():
            for booking in user.bookings:
                day = booking.get("day")
                if day and day not in schedule:
                    schedule[day] = {
                        "user": username,
                        "trainer": booking.get("trainer", ""),
                        "specialty": booking.get("specialty", ""),
                    }

        data_to_save = {
            "schedule": schedule,
            "trainers": trainers,
        }
        for username, user in users.items():
            data_to_save[username] = user.to_dict()

        with open(self.filepath, "w", encoding="utf-8") as file:
            json.dump(data_to_save, file, ensure_ascii=False, indent=2)
        return True
