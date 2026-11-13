"""Локальная проверка решения: запускает все три функции и сравнивает результат с эталонами курса."""
from solution import auto_renewal_sub, count_success_and_failure, sub_renewal_by_day

LOG = 'auto_purchase.log'


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read().strip()


assert count_success_and_failure(LOG) == (1034, 186), 'Задача 1: ответы не совпадают'
print('Задача 1: OK')

auto_renewal_sub(LOG)
assert read('auto_renewal_sub.txt') == read('cor_auto_renewal.txt'), 'Задача 2: ответы не совпадают'
print('Задача 2: OK')

sub_renewal_by_day(LOG)
assert read('weekdays.txt') == read('cor_weekdays.txt'), 'Задача 3: ответы не совпадают'
print('Задача 3: OK')

print('Поздравляем, все проверки пройдены!')
