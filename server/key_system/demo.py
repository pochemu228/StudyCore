from fastapi import FastAPI
import uvicorn
from key_system import KeySystem


app = FastAPI()
ks = KeySystem()

@app.get("/keys")
def get_all_keys():
    return ks.get_all_keys()

@app.get("/users")
def get_users():
    return ks.users

def main():
    print("=" * 60)
    print("ШКОЛЬНАЯ ИНФОРМАЦИОННАЯ СИСТЕМА")
    print("Модуль: КЛЮЧНИЦА")
    print("=" * 60)

    #показываем всех пользователей
    print("\n ПОЛЬЗОВАТЕЛИ СИСТЕМЫ:")
    print("-" * 40)
    for user in ks.users:
        print(f"ID: {user['id']}, Имя: {user['name']}, Роль: {user['role']}, QR: {user['qr']}")

    #показываем все ключи
    print("\n ВСЕ КЛЮЧИ:")
    print("-" * 40)
    for key in ks.get_all_keys():
        status_icon = "Доступно!" if key["status"] == "available" else "Выдано!"
        print(f"{status_icon} {key['number']} - Кабинет {key['room']} - {key['description']} ({key['status']})")

    #демонстрация 1:попытка выдать ключ учителю
    print("\n" + "=" * 60)
    print("ДЕМОНСТРАЦИЯ 1: Выдача ключа учителю")
    print("=" * 60)

    user_id = 1
    key_id = 1
    can_take, message = ks.can_user_take_key(user_id, key_id)
    if can_take:
        success, result_message = ks.issue_key(user_id, key_id)
        print(f" Результат выдачи: {result_message}")

    #запуск сервера
    print("\nЗапуск сервера на http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)

if __name__ == "__main__":
    main()