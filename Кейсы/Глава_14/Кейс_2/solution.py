"""Анализ рекламных кампаний: python3 solution.py [campaign_data.csv]."""
import csv
import sys
from collections import defaultdict
from datetime import date, timedelta

DATA_FILE = 'campaign_data.csv'
RESULT_FILE = 'platform_city_results.txt'


def read_campaigns(file_path):
    with open(file_path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def best_by_conversion(rows, column):
    """Значение столбца column с самой высокой средней конверсией."""
    groups = defaultdict(list)
    for row in rows:
        groups[row[column]].append(int(row['Конверсия']))
    return max(groups, key=lambda name: sum(groups[name]) / len(groups[name]))


def save_platform_city_shares(file_path, result_path=RESULT_FILE):
    """Сохраняет долю затрат каждого города внутри каждой платформы."""
    # словари сохраняют порядок первого появления, это и есть порядок групп в файле
    budgets = {}
    for row in read_campaigns(file_path):
        cities = budgets.setdefault(row['Платформа'], defaultdict(int))
        cities[row['Город']] += int(row['Бюджет'])

    with open(result_path, 'w', encoding='utf-8') as f:
        for platform, cities in budgets.items():
            total = sum(cities.values())
            f.write(f'Для группы {platform}:\n')
            for city, budget in sorted(cities.items(), key=lambda item: item[1], reverse=True):
                f.write(f'- Город: {city}, доля затрат на рекламу: {round(budget / total * 100, 2)}%\n')


def calculate_average_budget(file_path, platform):
    """Средний бюджет кампаний платформы; 0, если таких кампаний нет."""
    budgets = [int(row['Бюджет']) for row in read_campaigns(file_path) if row['Платформа'] == platform]
    if not budgets:
        return 0
    return round(sum(budgets) / len(budgets), 2)


def get_missing_campaign_dates(file_path):
    """Генерирует даты между первым и последним запуском, в которые кампании не запускались."""
    started = {date.fromisoformat(row['Начальная дата']) for row in read_campaigns(file_path)}
    day = min(started)
    while day < max(started):
        if day not in started:
            yield day
        day += timedelta(days=1)


def group_campaign_data(file_path):
    """Суммарный бюджет и количество кликов по городам, отсортировано по городу."""
    groups = {}
    for row in read_campaigns(file_path):
        group = groups.setdefault(row['Город'], {'Город': row['Город'], 'Количество кликов': 0.0, 'Суммарный бюджет': 0})
        group['Количество кликов'] += float(row['Клики'])
        group['Суммарный бюджет'] += int(row['Бюджет'])
    return sorted(groups.values(), key=lambda group: group['Город'])


def campaign_generator(file_path, city, budget):
    """Генерирует кампании города с бюджетом выше budget по возрастанию ID."""
    selected = [row for row in read_campaigns(file_path) if row['Город'] == city and int(row['Бюджет']) > budget]
    for row in sorted(selected, key=lambda row: int(row['ID Кампании'])):
        yield {
            'ID Кампании': row['ID Кампании'],
            'Тип': row['Тип кампании'],
            'Платформа': row['Платформа'],
            'Доход': row['Доход'],
        }


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else DATA_FILE
    campaigns = read_campaigns(path)

    most_effective_platform = best_by_conversion(campaigns, 'Платформа')
    most_successful_campaign_type = best_by_conversion(campaigns, 'Тип кампании')
    most_successful_city = best_by_conversion(campaigns, 'Город')
    print('Самая эффективная платформа:', most_effective_platform)
    print('Самый успешный тип кампании:', most_successful_campaign_type)
    print('Самый успешный город:', most_successful_city)

    save_platform_city_shares(path)
    print(f'Доли затрат сохранены в {RESULT_FILE}')

    print('Средний бюджет Google:', calculate_average_budget(path, 'Google'))

    print('Даты без запуска кампаний:')
    for missing_date in get_missing_campaign_dates(path):
        print(missing_date.strftime('%Y-%m-%d'))

    print('Бюджет и клики по городам:')
    for city_group in group_campaign_data(path):
        print(city_group)

    print('Кампании в Москве с бюджетом выше 25000:')
    for campaign in campaign_generator(path, 'Москва', 25000):
        print(campaign)
