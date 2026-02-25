# Бэкенд онлайн-магазина (Django)

Монолит на Django: пользователи, JWT, корзина, заказы, товары со склада. Цена для пользователя = закупочная цена + 20%.

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # для входа в админку
python manage.py runserver
```

- Сайт: http://127.0.0.1:8000/
- Админка: http://127.0.0.1:8000/admin/ (товары добавляются здесь)
- API: ниже

## API

Все эндпоинты магазина требуют JWT, кроме регистрации и выдачи токена.

### Регистрация и токены

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/auth/register/` | Регистрация: `{"username","email","password"}` |
| POST | `/api/auth/token/` | Токен: `{"username","password"}` → `access`, `refresh` |
| POST | `/api/auth/token/refresh/` | Обновление: `{"refresh":"..."}` → новый `access` |

В запросах к API передавать заголовок:  
`Authorization: Bearer <access>`

### Профиль и баланс

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/auth/profile/` | Профиль и баланс |
| POST | `/api/auth/topup/` | Пополнение: `{"amount": 100.50}` |

### Магазин

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/products/` | Список товаров (цена для пользователя уже +20%) |
| GET | `/api/cart/` | Корзина |
| POST | `/api/cart/items/` | Добавить в корзину: `{"product": <id>, "quantity": 1}` |
| PATCH | `/api/cart/items/<id>/` | Изменить количество: `{"quantity": 2}` |
| DELETE | `/api/cart/items/<id>/` | Удалить позицию из корзины |
| GET | `/api/orders/` | Мои заказы |
| POST | `/api/orders/create/` | Оформить заказ (списание с баланса, очистка корзины) |

## Модели

- **User** — пользователь (accounts), поле `balance`.
- **Product** — товар: название, описание, закупочная цена (`cost_price`), остаток на складе. В API отдаётся `user_price = cost_price * 1.2`.
- **Cart / CartItem** — корзина пользователя и позиции.
- **Order / OrderItem** — заказ и позиции с зафиксированной ценой.

Товары создаются и редактируются в админке: http://127.0.0.1:8000/admin/store/product/
