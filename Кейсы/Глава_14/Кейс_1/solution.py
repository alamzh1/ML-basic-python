"""Анализ логов автопродления подписок: python3 solution.py [auto_purchase.log]."""
import re
import sys
from datetime import date
from statistics import median_low

UPDATE_MARK = 'Обновляем подписку'
ERROR_LEVEL = 'ERROR'
# Cегодня 2022-07-19, количество людей с автопродлением подписки: 1
SUBSCRIBERS = re.compile(r'(\d{4}-\d{2}-\d{2}), количество людей с автопродлением подписки: (\d+)')
WEEKDAYS = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']


def read_lines(file_path):
    with open(file_path, encoding='utf-8') as f:
        return f.read().splitlines()


def log_date(line):
    """Дата записи из второго столбца лога."""
    return date.fromisoformat(line.split('|')[1].split()[0])


def count_success_and_failure(file_path):
    """Возвращает (успешные продления, ошибки при списании)."""
    updates = errors = 0
    for line in read_lines(file_path):
        if line.startswith(ERROR_LEVEL):
            errors += 1
        elif UPDATE_MARK in line:
            updates += 1
    # каждая ошибка относится к попытке обновления, успешные попытки - все остальные
    return updates - errors, errors


def auto_renewal_sub(log_file_path):
    """Сохраняет в auto_renewal_sub.txt сглаженное число клиентов с автопродлением."""
    by_day = {}
    for line in read_lines(log_file_path):
        found = SUBSCRIBERS.search(line)
        if found:
            day, count = found.group(1), int(found.group(2))
            # за день может быть несколько записей, берем максимум
            by_day[day] = max(by_day.get(day, 0), count)

    means, medians = [], []
    values = []
    for day in sorted(by_day):
        values.append(by_day[day])
        means.append(round(sum(values) / len(values), 2))
        # при четном числе значений берем нижнее из двух средних, как в эталоне курса
        medians.append(median_low(values))

    with open('auto_renewal_sub.txt', 'w', encoding='utf-8') as f:
        f.write(f'Среднее: {means}\nМедиана: {medians}\n')


def sub_renewal_by_day(file_path):
    """Сохраняет в weekdays.txt число успешных продлений по дням недели."""
    counts = [0] * 7
    last_update_weekday = None
    for line in read_lines(file_path):
        if line.startswith(ERROR_LEVEL):
            # ошибка отменяет попытку, записанную строкой выше
            counts[last_update_weekday] -= 1
        elif UPDATE_MARK in line:
            last_update_weekday = log_date(line).weekday()
            counts[last_update_weekday] += 1

    with open('weekdays.txt', 'w', encoding='utf-8') as f:
        f.write('Количество обновлений подписки по дням недели:\n')
        for name, count in zip(WEEKDAYS, counts):
            f.write(f'{name}: {count}\n')


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'auto_purchase.log'
    success, failure = count_success_and_failure(path)
    print(f'Успешных продлений: {success}, ошибок при списании: {failure}')
    auto_renewal_sub(path)
    print('Сглаженные значения сохранены в auto_renewal_sub.txt')
    sub_renewal_by_day(path)
    print('Продления по дням недели сохранены в weekdays.txt')
