"""Заготовка интеграции с CRM: модели Lead, Simulator и SalesFunnel.

Пример без сети (ответ CRM подменяется):  python3 solution.py
Пример с настоящей отправкой в CRM:       python3 solution.py --send   (нужен pip install requests)
"""
import sys

try:
    import requests
except ImportError:  # requests нужен только для реальной отправки в CRM
    requests = None


class Lead:
    """Лид — человек, оставивший заявку на сайте. current_stage — этап воронки, на котором он сейчас."""

    def __init__(self, lead_id, datetime, page, form_title, contacts, name):
        self.lead_id = lead_id
        self.datetime = datetime
        self.page = page
        self.form_title = form_title
        self.contacts = contacts
        self.name = name
        self.current_stage = None

    def to_dict(self):
        return {
            'lead_id': self.lead_id,
            'datetime': self.datetime,
            'page': self.page,
            'form_title': self.form_title,
            'contacts': self.contacts,
            'name': self.name,
        }

    def __repr__(self):
        return f'Lead({self.lead_id!r}, {self.name!r}, этап={self.current_stage!r})'


class Simulator:
    """Симулятор, через который человек оставил заявку."""

    def __init__(self, simulator_type, version):
        self.simulator_type = simulator_type
        self.version = version

    def to_dict(self):
        return {'simulator_type': self.simulator_type, 'version': self.version}

    def __repr__(self):
        return f'Simulator({self.simulator_type!r}, {self.version!r})'


class SalesFunnel:
    """Воронка продаж — последовательность этапов с уникальными именами."""

    crm_url = 'https://itresume.com/crm/api/leads'

    def __init__(self, stages=None):
        self.stages = []
        for stage in stages or []:
            self.add_stage(stage)

    def add_stage(self, stage_name):
        """Добавляет этап в конец воронки."""
        if stage_name in self.stages:
            raise ValueError(f'Этап {stage_name!r} уже есть в воронке')
        self.stages.append(stage_name)

    def send_to_crm(self, lead):
        """Отправляет данные лида в CRM. True, если CRM ответила кодом 200."""
        if requests is None:
            raise ImportError('Для отправки в CRM установите requests: pip install requests')
        crm_params = {
            'lead_id': lead.lead_id,
            'datetime': lead.datetime,
            'page': lead.page,
            'form_title': lead.form_title,
            'contacts': lead.contacts,
            'name': lead.name,
        }
        if hasattr(crm_params['datetime'], 'isoformat'):  # объект datetime в JSON не сериализуется
            crm_params['datetime'] = crm_params['datetime'].isoformat()
        try:
            response = requests.post(self.crm_url, json=crm_params)
        except requests.RequestException:  # нет сети, таймаут и т. п. — тоже неудачная отправка
            return False
        return response.status_code == 200

    def process_lead(self, lead):
        """Обрабатывает лид на текущем этапе и переводит на следующий. Возвращает список сообщений.

        Новый лид (или лид с этапом не из этой воронки) начинает с первого этапа. Этап сохраняется
        в lead.current_stage, поэтому повторный вызов продолжает с того места, где лид остановился.
        """
        if not self.stages:
            raise ValueError('В воронке нет этапов')

        if lead.current_stage not in self.stages:
            lead.current_stage = self.stages[0]
        current_stage = lead.current_stage

        messages = [f'Обработка лида {lead.lead_id} - Текущий этап: {current_stage}']
        if self.send_to_crm(lead):
            messages.append('Данные лида успешно отправлены в CRM')
        else:
            messages.append('Не удалось отправить данные лида в CRM')

        next_index = self.stages.index(current_stage) + 1
        if next_index < len(self.stages):
            lead.current_stage = self.stages[next_index]
            messages.append(f'Перемещаем лид {lead.lead_id} на следующий этап: {lead.current_stage}')
        else:
            messages.append(f'Лид {lead.lead_id} достиг конца воронки')
        return messages


class FakeResponse:
    """Подмена ответа CRM для запуска без сети."""

    def __init__(self, status_code):
        self.status_code = status_code


class FakeRequests:
    """Подмена модуля requests: запоминает отправленные данные и отвечает заданным кодом."""

    RequestException = OSError

    def __init__(self, status_code=200):
        self.status_code = status_code
        self.sent = []

    def post(self, url, json=None, **kwargs):
        self.sent.append((url, json))
        return FakeResponse(self.status_code)


if __name__ == '__main__':
    if '--send' not in sys.argv:
        requests = FakeRequests(200)
        print('Режим без сети: ответ CRM подменен (код 200). Для реальной отправки: --send\n')

    lead = Lead(1, '2023-05-06 20:43:45', '/simulator', 'Записаться на симулятор', 'ivan@example.com', 'Иван')
    simulator = Simulator('SQL', '1.0')
    funnel = SalesFunnel(['Заявка', 'Звонок', 'Оплата'])

    print('Лид:', lead.to_dict())
    print('Симулятор:', simulator.to_dict())
    print('Этапы воронки:', funnel.stages, '\n')

    for _ in funnel.stages:
        for message in funnel.process_lead(lead):
            print(message)
        print()
