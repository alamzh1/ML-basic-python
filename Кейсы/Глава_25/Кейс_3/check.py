"""Локальная проверка: видимые ячейки проверки курса (задачи 2 и 3) и тесты по ТЗ для задач 1 и 4.
Сеть не нужна: requests подменяется."""
import solution
from solution import FakeRequests, Lead, SalesFunnel, Simulator

# Задача 1: Lead
lead = Lead(1, '2023-05-06 20:43:45', '/page', 'Заявка', '+7 900 000-00-00', 'Иван')
assert lead.to_dict() == {'lead_id': 1, 'datetime': '2023-05-06 20:43:45', 'page': '/page',
                          'form_title': 'Заявка', 'contacts': '+7 900 000-00-00', 'name': 'Иван'}
print('Задача 1: OK')

# Задача 2: та же проверка, что в курсе
simulator = Simulator('Type A', '1.0')
assert simulator.to_dict() == {'simulator_type': 'Type A', 'version': '1.0'}, 'Задача 2: ответы не совпадают'
print('Задача 2: OK')

# Задача 3: та же проверка, что в курсе
funnel = SalesFunnel()
funnel.add_stage('Stage 1')
funnel.add_stage('Stage 2')
funnel.add_stage('Stage 3')
assert funnel.stages == ['Stage 1', 'Stage 2', 'Stage 3'], 'Задача 3: ответы не совпадают'
assert SalesFunnel(['A', 'B']).stages == ['A', 'B']
print('Задача 3: OK')

# Задача 4: process_lead, CRM отвечает 200
solution.requests = fake = FakeRequests(200)
assert funnel.process_lead(lead) == ['Обработка лида 1 - Текущий этап: Stage 1',
                                     'Данные лида успешно отправлены в CRM',
                                     'Перемещаем лид 1 на следующий этап: Stage 2']
assert lead.current_stage == 'Stage 2'
assert fake.sent == [('https://itresume.com/crm/api/leads', lead.to_dict())]

# Лид продолжает с сохраненного этапа и доходит до конца воронки
assert funnel.process_lead(lead)[-1] == 'Перемещаем лид 1 на следующий этап: Stage 3'
assert funnel.process_lead(lead) == ['Обработка лида 1 - Текущий этап: Stage 3',
                                     'Данные лида успешно отправлены в CRM',
                                     'Лид 1 достиг конца воронки']

# Любой код, кроме 200, — ошибка отправки
solution.requests = FakeRequests(500)
assert funnel.process_lead(Lead(2, '2023-05-07', '/p', 'f', 'c', 'n'))[1] == 'Не удалось отправить данные лида в CRM'


# Ошибка сети — тоже неудачная отправка, а не падение программы
class BrokenRequests(FakeRequests):
    def post(self, url, json=None, **kwargs):
        raise self.RequestException('нет сети')


solution.requests = BrokenRequests()
assert funnel.process_lead(Lead(3, '2023-05-07', '/p', 'f', 'c', 'n'))[1] == 'Не удалось отправить данные лида в CRM'
print('Задача 4: OK')

print('Поздравляем, все проверки пройдены!')
