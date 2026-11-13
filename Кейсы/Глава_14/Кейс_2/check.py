"""Локальная проверка решения: повторяет ячейки проверки курса с эталонными файлами."""
from solution import (best_by_conversion, calculate_average_budget, campaign_generator, get_missing_campaign_dates,
                      group_campaign_data, read_campaigns, save_platform_city_shares)

DATA = 'campaign_data.csv'

with open('marketing_campaigns.txt', encoding='utf-8') as f:
    answers = f.read().split('\n')

rows = read_campaigns(DATA)
assert best_by_conversion(rows, 'Платформа') == answers[0], 'Платформа'
assert best_by_conversion(rows, 'Тип кампании') == answers[1], 'Тип кампании'
assert best_by_conversion(rows, 'Город') == answers[2], 'Город'
print('Лучшие по конверсии: OK')

save_platform_city_shares(DATA)
with open('platform_city_results.txt', encoding='utf-8') as f:
    user_answer = f.readlines()
with open('cor_platform.txt', encoding='utf-8') as f:
    assert user_answer == f.readlines(), 'Доли затрат'
print('Доли затрат: OK')

assert str(calculate_average_budget(DATA, 'Google')) == answers[3], 'Средний бюджет Google'
assert str(calculate_average_budget(DATA, 'Вконтакте')) == answers[4], 'Средний бюджет Вконтакте'
print('Средний бюджет: OK')

missing = [day.strftime('%Y-%m-%d') for day in get_missing_campaign_dates(DATA)]
assert str(missing) == answers[5], 'Даты без запуска'
print('Даты без запуска: OK')

assert str(group_campaign_data(DATA)) == answers[6], 'Группировка по городам'
print('Группировка по городам: OK')

assert str(list(campaign_generator(DATA, 'Москва', 48000))) == answers[7], 'Генератор: Москва'
# Код этой проверки в задании скрыт, город и порог подобраны по эталонному ответу
assert str(list(campaign_generator(DATA, 'Казань', 47000))) == answers[8], 'Генератор: Казань'
print('Генератор кампаний: OK')

print('Поздравляем, все проверки пройдены!')
