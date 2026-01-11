import requests
BASE_URL = 'http://127.0.0.1:8000/api/'
AUTH_URL = BASE_URL + 'auth/'
CART_ITEMS_URL = 'http://127.0.0.1:8000/api/cart_item/'

PHONE_NUMBER = input('Введите номер телефона: ')
PASSWORD = input('Введите пароль: ')

def get_token(phone_number, password):
    data = {
        'phone_number' : phone_number,
        'password' : password,

    }
    response = requests.post(AUTH_URL, json=data) #Отправляет POST-запрос на /api/auth/ с данными телефона и пароля в JSON-формате.
    response.raise_for_status() # Проверяет статус ответа (raise_for_status() — выбросит ошибку, если статус не 2xx).
    token = response.json().get('token') # Извлекает токен из ответа JSON. Если токена нет, выбрасывает исключение.
    if not token:
        raise Exception('Токен не получен')
    return token # Цель: Получить токен аутентификации для дальнейших запросов



def list_cart_items(headers): # функция возвращает все позиции корзины
    response = requests.get(CART_ITEMS_URL, headers=headers) # Отправляет GET-запрос на /api/cart_item/ с заголовками (включая токен авторизации).
    response.raise_for_status()
    return response.json() # Возвращает список позиций корзины в виде JSON.

def add_cart_item(headers, menu_id, quantity): # функция для добавления новых позиций корзины
    data = {
        'menu': menu_id,
        'quantity': quantity
    }
    response = requests.post(CART_ITEMS_URL, json=data, headers=headers) # Отправляет POST-запрос на /api/cart_item/ с данными: menu (ID блюда) и quantity (количество).
    response.raise_for_status()
    return response.json()

def update_cart_item(headers, item_id, quantity): # функция для обновления количества элементов корзины
    url = f'{CART_ITEMS_URL}{item_id}/'
    data = {
        'quantity': quantity
    }
    response = requests.patch(url, json=data, headers=headers) # Отправляет PATCH-запрос на /api/cart_item/{item_id}/ с новыми данными количества.
    response.raise_for_status()
    return response.json()

def delete_cart_item(headers, item_id):
    url = f'{CART_ITEMS_URL}{item_id}/'
    response = requests.delete(url, headers=headers) # Отправляет DELETE-запрос на /api/cart_item/{item_id}/
    if response.status_code == 204:
        print(f"Позиция корзины {item_id} успешно удалена!")
    else:
        response.raise_for_status()

if __name__ == "__main__":
    # получаем токен
    token = get_token(PHONE_NUMBER, PASSWORD)
    print('Токен получен:', token)

    headers = {
        'Authorization' : f'Token {token}',
        'Content-Type' : 'application/json',

    }

    items = list_cart_items(headers)
    print("Текущие позиции корзины")
    for item in items:
        print(item)

    #new_item = add_cart_item(headers, menu_id=18, quantity=5)
    #new_item_2 = add_cart_item(headers, menu_id=20, quantity=5)
    #print('Добавлен новый товар:', new_item, new_item_2)

    # updated_item = update_cart_item(headers, item_id=14, quantity=3)
    # print('Обновлен товар:', updated_item)

    # delete_cart_item(headers, item_id=13)

