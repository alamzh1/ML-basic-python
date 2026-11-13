"""ETL для продаж интернет-магазина: python3 solution.py [sales_data.csv] [filtered_sales.csv]."""
import csv
import sys
import datetime as dt  # не `from datetime import date`: в Colab проверка перезаписывает глобальное имя date

FIELDS = ('id', 'date', 'amount', 'product')


class Sale:
    """Одна продажа: идентификатор, дата в формате ГГГГ-ММ-ДД, сумма и название товара."""

    def __init__(self, id, date, amount, product):
        self.set_id(id)
        self.set_date(date)
        self.set_amount(amount)
        self.set_product(product)

    @classmethod
    def from_dict(cls, record):
        """Продажа из словаря с ключами id, date, amount, product (строка CSV, запись из БД и т. п.)."""
        return cls(*(record[field] for field in FIELDS))

    def to_dict(self):
        return {'id': self._id, 'date': self._date, 'amount': self._amount, 'product': self._product}

    def get_id(self):
        return self._id

    def set_id(self, value):
        self._id = str(value)

    def get_date(self):
        return self._date

    def set_date(self, value):
        self._date = str(value)
        dt.date.fromisoformat(self._date)  # ошибка, если дата некорректна

    def get_amount(self):
        return self._amount

    def set_amount(self, value):
        self._amount = float(value)

    def get_product(self):
        return self._product

    def set_product(self, value):
        self._product = str(value)

    def __repr__(self):
        return f'Sale({self._id!r}, {self._date!r}, {self._amount!r}, {self._product!r})'


class Extraction:
    """Извлечение продаж из источников. Новый источник — новый метод класса, который
    получает записи-словари и передает их в from_records."""

    sale_class = Sale

    @classmethod
    def from_records(cls, records):
        """Список продаж из любых записей-словарей."""
        return [cls.sale_class.from_dict(record) for record in records]

    @classmethod
    def from_csv(cls, file_path):
        with open(file_path, encoding='utf-8', newline='') as f:
            return cls.from_records(csv.DictReader(f))


class Transformation:
    """Фильтрация продаж. Границы входят в промежуток."""

    @staticmethod
    def filter_by_date(sales_data, start_date, end_date):
        start, end = dt.date.fromisoformat(str(start_date)), dt.date.fromisoformat(str(end_date))
        return [sale for sale in sales_data if start <= dt.date.fromisoformat(sale.get_date()) <= end]

    @staticmethod
    def filter_by_amount(sales_data, min_amount, max_amount):
        return [sale for sale in sales_data if min_amount <= sale.get_amount() <= max_amount]


class Analysis(Transformation):
    """Базовая аналитика; наследует фильтры, чтобы считать метрики по отфильтрованным данным."""

    @staticmethod
    def calculate_total_sales(sales_data):
        return round(sum(sale.get_amount() for sale in sales_data), 2)

    @staticmethod
    def calculate_average_sales(sales_data):
        if not sales_data:
            return 0.0
        return round(sum(sale.get_amount() for sale in sales_data) / len(sales_data), 2)


class Loading:
    """Сохранение продаж в целевую систему."""

    @staticmethod
    def to_csv(sales_data, file_path):
        with open(file_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\n')
            writer.writeheader()
            writer.writerows(sale.to_dict() for sale in sales_data)


if __name__ == '__main__':
    source = sys.argv[1] if len(sys.argv) > 1 else 'sales_data.csv'
    target = sys.argv[2] if len(sys.argv) > 2 else 'filtered_sales.csv'

    sales = Extraction.from_csv(source)
    filtered = Transformation.filter_by_date(sales, '2023-01-01', '2023-06-30')
    filtered = Transformation.filter_by_amount(filtered, 100, 1000)
    Loading.to_csv(filtered, target)

    print('Продаж загружено:', len(sales))
    print('Общая сумма продаж:', Analysis.calculate_total_sales(sales))
    print('Средняя сумма продажи:', Analysis.calculate_average_sales(sales))
    print('После фильтров (2023-01-01 — 2023-06-30, сумма 100–1000):', len(filtered))
    print('Результат сохранен в', target)
