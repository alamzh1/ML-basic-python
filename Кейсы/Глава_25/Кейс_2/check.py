"""Локальная проверка: ячейка проверки задачи 2 из курса и тесты для задач 1 и 3, чьи проверки в курсе скрыты."""
from solution import Analysis, EnhancedAnalysis, Project, Task, build_example_project

# Задача 1: Task и Project
task = Task(10, 'Тест', 'Описание', 'Ожидание', 2)
assert (task.get_task_id(), task.get_name(), task.get_description(), task.get_status(), task.get_duration()) == \
       (10, 'Тест', 'Описание', 'Ожидание', 2)
task.set_status('Завершена')
assert task.status == task.get_status() == 'Завершена'

project = Project()
project.add_task(task)
project.add_task(Task(11, 'Другая', 'Еще одна', 'Ожидание', 1))
assert [t.get_task_id() for t in project] == [10, 11]
assert project.get_all_tasks() == list(project)
try:
    project.add_task(Task(10, 'Дубль', '', 'Ожидание', 1))
except ValueError:
    pass
else:
    raise AssertionError('Задача 1: повторный идентификатор должен вызывать ошибку')
assert project.remove_task(10) is task and project.remove_task(10) is None
assert len(project.get_all_tasks()) == 1
print('Задача 1: OK')

# Задача 2: та же проверка, что в курсе
project = build_example_project()
res2 = Analysis.count_tasks(project)
res3 = Analysis.count_tasks_by_status(project, 'Выполняется')
res4 = Analysis.find_longest_task(project).get_name()
assert (res2, res3, res4) == (4, 3, 'Задача 1'), 'Задача 2: ответы не совпадают'
assert Analysis.find_longest_task(Project()) is None
print('Задача 2: OK')

# Задача 3: EnhancedAnalysis
assert issubclass(EnhancedAnalysis, Analysis) and EnhancedAnalysis.count_tasks(project) == 4
names = lambda tasks: [t.get_name() for t in tasks]
assert names(EnhancedAnalysis.find_tasks_with_keywords(project, ['отчет'])) == ['Задача 1', 'Задача 3']
assert names(EnhancedAnalysis.find_tasks_with_keywords(project, 'ДАШБОРД')) == ['Задача 4']
assert names(EnhancedAnalysis.find_tasks_with_keywords(project, ['задача 2', 'выгрузку'])) == ['Задача 2']
assert EnhancedAnalysis.find_tasks_with_keywords(project, ['нет такого']) == []
print('Задача 3: OK')

print('Поздравляем, все проверки пройдены!')
