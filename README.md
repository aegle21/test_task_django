Test task django 
---------------------
## Залежності:

- Python 3.9+
- PostgresQL 14
-----------

## Сурперкористувач:

login: Admin
psw: 123
-----------


# Заповнення БД
python manage.py shell
Table.objects.bulk_create([
    Table(name="Table 1"),
    Table(name="Table 2"),
    Table(name="Table 3"),
    Table(name="Table 4"),
])

# Отримати всі столики
curl -s http://127.0.0.1:8000/

# Перевірити доступність 
curl -s "http://127.0.0.1:8000/?date=01.07.2023T20:00"

# Створити бронювання 
curl -s -X POST http://127.0.0.1:8000/ \
  -H "Content-Type: application/json" \
  -d '{"client_name":"Alex","client_phone":"0931234567","date":"29.06.2023T20:00","table":2}'

# Створити бронювання (повторно) для перевірки чи перевіряється таймслот
curl -s -X POST http://127.0.0.1:8000/ \
  -H "Content-Type: application/json" \
  -d '{"client_name":"Alex","client_phone":"0931234567","date":"29.06.2023T20:00","table":2}'

# Перевірка не валідного запиту
curl -s -X PUT http://127.0.0.1:8000/ \
  -H "Content-Type: application/json" \
  -d '{"client_name":"Alex","client_phone":"0931234567","date":"29.06.2023T20:00","table":2}'

curl -s "http://127.0.0.1:8000/?date=wrongformat"

curl -s -X POST http://127.0.0.1:8000/booking/ \
  -H "Content-Type: application/json" \
  -d '{"client_name":"Test","client_phone":"000","date":"01.07.2023T20:00","table":999}'




