"""Локальная проверка решения: сравнивает результаты с ответами из ячеек проверки курса."""
from solution import average_hours_per_day, average_problems_per_session, average_solve_time, most_popular_hour, read_events

events = read_events('codesubmit.csv')

assert average_solve_time(events) == 611.86, 'Задача 1: ответы не совпадают'
print('Задача 1: OK')

assert average_hours_per_day(events) == 1.7, 'Задача 2: ответы не совпадают'
print('Задача 2: OK')

assert average_problems_per_session(events) == 3.14, 'Задача 3: ответы не совпадают'
print('Задача 3: OK')

# Ответ на задачу 4 в условии скрыт, поэтому проверяем его напрямую по данным
users_by_hour = {}
for event in events:
    users_by_hour.setdefault(event['created_at'].hour, set()).add(event['user_id'])
counts = {hour: len(users) for hour, users in users_by_hour.items()}
assert counts[most_popular_hour(events)] == max(counts.values())
assert list(counts.values()).count(max(counts.values())) == 1, 'Задача 4: несколько часов с максимумом'
print('Задача 4: OK (эталона нет, пересчет по данным)')

print('Поздравляем, все проверки пройдены!')
