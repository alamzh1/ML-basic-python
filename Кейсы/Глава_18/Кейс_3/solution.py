"""Анализ пользовательских сессий: python3 solution.py [sessions.csv]."""
import csv
import json
import sys
from collections import Counter
from datetime import datetime

CONVERSION_PAGE = 'conversion'


def parse_session(user_id, raw_session):
    """Превращает JSON-строку сессии в словарь с датами типа datetime."""
    start, duration, pages = json.loads(raw_session)
    return {
        'user_id': user_id,
        'start': datetime.fromisoformat(start),
        'duration': duration,
        'pages': [(page, datetime.fromisoformat(visited_at)) for page, visited_at in pages],
    }


def read_sessions(file_path):
    """Список сессий из CSV-файла со столбцами user_id и session."""
    with open(file_path, encoding='utf-8', newline='') as f:
        return [parse_session(row['user_id'], row['session']) for row in csv.DictReader(f)]


def get_time_to_conversion(sessions):
    """Среднее время в секундах от начала сессии до целевого действия."""
    times = [
        (visited_at - session['start']).total_seconds()
        for session in sessions
        for page, visited_at in session['pages']
        if page == CONVERSION_PAGE
    ]
    return round(sum(times) / len(times), 2)


def get_session_duration(sessions):
    """Средняя длительность сессии в секундах."""
    return round(sum(session['duration'] for session in sessions) / len(sessions), 2)


def get_daily_session_count(sessions):
    """Среднее число сессий на один активный день пользователя. День определяется по началу сессии."""
    counts = Counter((session['user_id'], session['start'].date()) for session in sessions)
    return round(sum(counts.values()) / len(counts), 2)


def get_average_session_count(sessions):
    """Среднее число сессий на одного пользователя."""
    counts = Counter(session['user_id'] for session in sessions)
    return round(sum(counts.values()) / len(counts), 2)


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'sessions.csv'
    data = read_sessions(path)

    res = get_time_to_conversion(data)
    res2 = get_session_duration(data)
    res3 = get_daily_session_count(data)
    res4 = get_average_session_count(data)

    print('Среднее время до целевого действия, секунд:', res)
    print('Средняя длительность сессии, секунд:', res2)
    print('Среднее число сессий за активный день:', res3)
    print('Среднее число сессий на пользователя:', res4)
