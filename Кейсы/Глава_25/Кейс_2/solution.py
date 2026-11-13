"""Трекер задач: классы Task, Project, Analysis, EnhancedAnalysis. Пример: python3 solution.py"""


class Task:
    """Задача проекта. Атрибуты доступны напрямую (task.name) и через геттеры/сеттеры (task.get_name())."""

    def __init__(self, task_id, name, description='', status='Ожидание', duration=0):
        self.task_id = task_id
        self.name = name
        self.description = description
        self.status = status
        self.duration = duration

    def get_task_id(self):
        return self.task_id

    def set_task_id(self, value):
        self.task_id = value

    def get_name(self):
        return self.name

    def set_name(self, value):
        self.name = value

    def get_description(self):
        return self.description

    def set_description(self, value):
        self.description = value

    def get_status(self):
        return self.status

    def set_status(self, value):
        self.status = value

    def get_duration(self):
        return self.duration

    def set_duration(self, value):
        self.duration = value

    def __repr__(self):
        return (f'Task({self.task_id!r}, {self.name!r}, {self.description!r}, '
                f'{self.status!r}, {self.duration!r})')

    def __str__(self):
        return f'[{self.task_id}] {self.name} — {self.status}, {self.duration}'


class Project:
    """Проект со списком задач. Идентификаторы задач внутри проекта уникальны."""

    def __init__(self, name='', tasks=None):
        self.name = name
        self.tasks = []
        for task in tasks or []:
            self.add_task(task)

    def add_task(self, task):
        if any(existing.get_task_id() == task.get_task_id() for existing in self.tasks):
            raise ValueError(f'Задача с идентификатором {task.get_task_id()!r} уже есть в проекте')
        self.tasks.append(task)

    def remove_task(self, task_id):
        """Удаляет задачу по идентификатору и возвращает ее; None, если такой задачи нет."""
        for index, task in enumerate(self.tasks):
            if task.get_task_id() == task_id:
                return self.tasks.pop(index)
        return None

    def get_all_tasks(self):
        return list(self.tasks)

    def __iter__(self):
        return iter(list(self.tasks))

    def __len__(self):
        return len(self.tasks)


class Analysis:
    """Базовая аналитика по задачам проекта."""

    @staticmethod
    def count_tasks(project):
        return sum(1 for _ in project)

    @staticmethod
    def count_tasks_by_status(project, status):
        """Число задач в статусе; регистр и пробелы по краям не важны."""
        wanted = str(status).strip().casefold()
        return sum(1 for task in project if str(task.get_status()).strip().casefold() == wanted)

    @staticmethod
    def find_longest_task(project):
        """Задача с наибольшей длительностью (при равенстве — первая); None для пустого проекта."""
        return max(project, key=lambda task: task.get_duration(), default=None)


class EnhancedAnalysis(Analysis):
    """Расширенная аналитика: все методы Analysis плюс поиск по ключевым словам."""

    @staticmethod
    def find_tasks_with_keywords(project, keywords):
        """Задачи, в названии или описании которых есть хотя бы одно из ключевых слов (без учета регистра).
        keywords — строка или список строк."""
        if isinstance(keywords, str):
            keywords = [keywords]
        words = [word.casefold() for word in keywords if word]
        return [
            task for task in project
            if any(word in f'{task.get_name()} {task.get_description()}'.casefold() for word in words)
        ]


def build_example_project():
    """Пример проекта, на котором работают проверки курса."""
    project = Project('Пример')
    project.add_task(Task(1, 'Задача 1', 'Подготовить отчет по продажам', 'Выполняется', 10))
    project.add_task(Task(2, 'Задача 2', 'Настроить выгрузку данных', 'Выполняется', 5))
    project.add_task(Task(3, 'Задача 3', 'Проверить отчет', 'Завершена', 3))
    project.add_task(Task(4, 'Задача 4', 'Обновить дашборд', 'Выполняется', 7))
    return project


if __name__ == '__main__':
    example = build_example_project()

    print('Задачи проекта:')
    for item in example:
        print(' ', item)

    print('Всего задач:', Analysis.count_tasks(example))
    print('Выполняется:', Analysis.count_tasks_by_status(example, 'Выполняется'))
    print('Самая долгая:', Analysis.find_longest_task(example).get_name())
    found = EnhancedAnalysis.find_tasks_with_keywords(example, ['отчет', 'дашборд'])
    print('Со словами «отчет» или «дашборд»:', [item.get_name() for item in found])
