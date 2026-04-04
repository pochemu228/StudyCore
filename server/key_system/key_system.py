from datetime import datetime


class KeySystem:

    def __init__(self):
        #бд ключей(простой список для демонстрации)
        self.keys_database = []
        #история выдач ключей
        self.issue_history = []
        #список пользователей
        self.users = []

        #инициализируем тестовые данные
        self.init_test_data()

    def init_test_data(self):
        #добавляем тестовые 
        # ключи
        self.keys_database = [
            {"id": 1, "number": "K-101", "room": "101", "status": "available",
             "description": "Ключ от кабинета математики"},
            {"id": 2, "number": "K-102", "room": "102", "status": "available",
             "description": "Ключ от кабинета русского языка"},
            {"id": 3, "number": "K-201", "room": "201", "status": "available",
             "description": "Ключ от кабинета физики"},
            {"id": 4, "number": "K-202", "room": "202", "status": "available", "description": "Ключ от кабинета химии"},
            {"id": 5, "number": "K-LIB", "room": "LIB", "status": "available", "description": "Ключ от библиотеки"},
            {"id": 6, "number": "K-DIR", "room": "DIR", "status": "available",
             "description": "Ключ от кабинета директора"},
            {"id": 7, "number": "K-TCH", "room": "TCH", "status": "available", "description": "Ключ от учительской"},
        ]

        #добавляем тестовых пользователей с ролями
        self.users = [
            {"id": 1, "name": "Иванов Иван", "role": "teacher", "qr": "QR-001"},
            {"id": 2, "name": "Петров Петр", "role": "security", "qr": "QR-002"},
            {"id": 3, "name": "Сидорова Анна", "role": "librarian", "qr": "QR-003"},
            {"id": 4, "name": "Смирнов Алексей", "role": "admin", "qr": "QR-004"},
            {"id": 5, "name": "Козлова Елена", "role": "head_teacher", "qr": "QR-005"},
        ]

        #права на получение ключей(какие роли могут брать ключи из каких кабинетов)
        self.permissions = {
            "teacher": ["101", "102", "201", "202", "TCH"],  #учителя могут брать ключи от кабинетов и учительской
            "security": ["101", "102", "201", "202", "LIB", "DIR", "TCH"],  #охрана может брать любые ключи
            "librarian": ["LIB"],  #библиотекарь — только ключ от библиотеки
            "admin": ["101", "102", "201", "202", "LIB", "DIR", "TCH"],  #админ может всё
            "head_teacher": ["101", "102", "201", "202", "LIB", "DIR", "TCH"],  #завуч может всё кроме склада
        }

    def get_user_by_qr(self, qr_code):
        for user in self.users:
            if user["qr"] == qr_code:
                return user
        return None

    def get_user_roles(self, user_id):
        for user in self.users:
            if user["id"] == user_id:
                return [user["role"]]  #в демо версии у пользователя одна роль
        return []

    def get_all_keys(self):
        return self.keys_database.copy()

    def get_available_keys(self):
        return [key for key in self.keys_database if key["status"] == "available"]

    def get_issued_keys(self):
        issued = []
        for key in self.keys_database:
            if key["status"] == "issued":
                #ищем,кому выдан
                for issue in self.issue_history:
                    if issue["key_id"] == key["id"] and issue["return_time"] is None:
                        key_with_user = key.copy()
                        key_with_user["issued_to"] = issue["user_name"]
                        key_with_user["issue_time"] = issue["issue_time"]
                        issued.append(key_with_user)
                        break
        return issued

    def can_user_take_key(self, user_id, key_id):
        #получаем пользователя
        user = None
        for u in self.users:
            if u["id"] == user_id:
                user = u
                break

        if not user:
            return False, "Пользователь не найден"

        #получаем ключ
        key = None
        for k in self.keys_database:
            if k["id"] == key_id:
                key = k
                break

        if not key:
            return False, "Ключ не найден"

        #проверяем статус ключа
        if key["status"] != "available":
            return False, f"Ключ {key['number']} сейчас недоступен"

        #проверяем права пользователя
        user_role = user["role"]
        if user_role in self.permissions:
            if key["room"] in self.permissions[user_role]:
                return True, "Доступ разрешен"
            else:
                return False, f"У вас нет прав на получение ключа от кабинета {key['room']}"

        return False, "У вашей роли нет прав на получение ключей"

    def issue_key(self, user_id, key_id):
        #проверяем,можно ли выдать ключ
        can_issue, message = self.can_user_take_key(user_id, key_id)
        if not can_issue:
            return False, message

        #получаем информацию о пользователе
        user = None
        for u in self.users:
            if u["id"] == user_id:
                user = u
                break

        #получаем информацию о ключе
        key = None
        for i, k in enumerate(self.keys_database):
            if k["id"] == key_id:
                key = k
                #меняем статус ключа
                self.keys_database[i]["status"] = "issued"
                break

        #записываем в историю
        self.issue_history.append({
            "id": len(self.issue_history) + 1,
            "key_id": key_id,
            "key_number": key["number"],
            "user_id": user_id,
            "user_name": user["name"],
            "issue_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "return_time": None
        })

        return True, f"Ключ {key['number']} выдан пользователю {user['name']}"

    def return_key(self, key_id):
        #находим ключ
        for i, key in enumerate(self.keys_database):
            if key["id"] == key_id:
                if key["status"] != "issued":
                    return False, "Ключ не был выдан"

                #меняем статус
                self.keys_database[i]["status"] = "available"

                #обновляем историю
                for j, issue in enumerate(self.issue_history):
                    if issue["key_id"] == key_id and issue["return_time"] is None:
                        self.issue_history[j]["return_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        break

                return True, f"Ключ {key['number']} возвращен"

        return False, "Ключ не найден"

    def get_key_history(self, key_id=None):
        if key_id:
            return [issue for issue in self.issue_history if issue["key_id"] == key_id]
        return self.issue_history.copy()