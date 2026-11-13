"""Анализ активности пользователей платформы: python3 solution.py [codesubmit.csv]."""
import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta

SESSION_GAP = timedelta(hours=1)


def read_events(file_path):
    """Список событий, отсортированный по времени; created_at переведен в datetime."""
    with open(file_path, encoding='utf-8', newline='') as f:
        events = list(csv.DictReader(f, delimiter=';'))
    for event in events:
        event['created_at'] = datetime.fromisoformat(event['created_at'])
    return sorted(events, key=lambda event: event['created_at'])


def average_solve_time(events):
    """Среднее время решения в секундах: сначала среднее по каждой задаче, затем общее среднее."""
    first_attempt = {}
    first_success = {}
    for event in events:
        key = event['user_id'], event['problem_id']
        first_attempt.setdefault(key, event['created_at'])
        if event['is_correct'] == '1':
            first_success.setdefault(key, event['created_at'])

    by_problem = defaultdict(list)
    for key, success_time in first_success.items():
        seconds = (success_time - first_attempt[key]).total_seconds()
        if seconds > 0:  # решившие с первой попытки считаются выбросами
            by_problem[key[1]].append(seconds)

    problem_means = [sum(times) / len(times) for times in by_problem.values()]
    return round(sum(problem_means) / len(problem_means), 2)


def average_hours_per_day(events):
    """Среднее число часов в день на платформе: от первого до последнего действия пользователя за день."""
    days = defaultdict(list)
    for event in events:
        days[event['user_id'], event['created_at'].date()].append(event['created_at'])

    hours = [(max(times) - min(times)).total_seconds() / 3600 for times in days.values()]
    return round(sum(hours) / len(hours), 2)


def average_problems_per_session(events):
    """Среднее число разных задач за сеанс. Новый сеанс начинается после перерыва больше часа."""
    last_seen = {}
    session_problems = []  # по одному множеству задач на сеанс
    current = {}  # пользователь -> множество задач его текущего сеанса
    for event in events:
        user, moment = event['user_id'], event['created_at']
        if user not in last_seen or moment - last_seen[user] > SESSION_GAP:
            current[user] = set()
            session_problems.append(current[user])
        current[user].add(event['problem_id'])
        last_seen[user] = moment

    return round(sum(len(problems) for problems in session_problems) / len(session_problems), 2)


def most_popular_hour(events):
    """Начало часа, в который активно больше всего уникальных пользователей."""
    users_by_hour = defaultdict(set)
    for event in events:
        users_by_hour[event['created_at'].hour].add(event['user_id'])
    return max(users_by_hour, key=lambda hour: len(users_by_hour[hour]))


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'codesubmit.csv'
    data = read_events(path)

    res = average_solve_time(data)
    res2 = average_hours_per_day(data)
    res3 = average_problems_per_session(data)
    res4 = most_popular_hour(data)

    print('Среднее время решения задачи, секунд:', res)
    print('Среднее время на платформе в день, часов:', res2)
    print('Среднее число задач за активный сеанс:', res3)
    print('Самый популярный час, начало периода:', res4)
