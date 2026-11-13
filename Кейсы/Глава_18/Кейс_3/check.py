"""Локальная проверка решения: сравнивает результаты с ответами из ячеек проверки курса."""
from solution import (
    get_average_session_count,
    get_daily_session_count,
    get_session_duration,
    get_time_to_conversion,
    read_sessions,
)

sessions = read_sessions('sessions.csv')

assert get_time_to_conversion(sessions) == 467.24, 'Задача 1: ответы не совпадают'
print('Задача 1: OK')

assert get_session_duration(sessions) == 901.35, 'Задача 2: ответы не совпадают'
print('Задача 2: OK')

assert get_daily_session_count(sessions) == 1.11, 'Задача 3: ответы не совпадают'
print('Задача 3: OK')

assert get_average_session_count(sessions) == 5.28, 'Задача 4: ответы не совпадают'
print('Задача 4: OK')

print('Поздравляем, все проверки пройдены!')
