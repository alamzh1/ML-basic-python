"""Локальная проверка решения: повторяет ячейки проверки курса."""
import csv

from solution import Analysis, Extraction, Loading, Transformation


def rows(sales):
    return [(s.get_id(), s.get_date(), s.get_amount(), s.get_product()) for s in sales]


def read_csv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return [(r['id'], r['date'], float(r['amount']), r['product']) for r in csv.DictReader(f)]


a = Extraction.from_csv('sales_data.csv')
assert rows(a[5:105:25]) == [('6', '2022-08-04', 843.69, 'Product 3'),
                             ('31', '2022-11-06', 131.6, 'Product 8'),
                             ('56', '2023-06-24', 747.08, 'Product 8'),
                             ('81', '2023-05-09', 658.02, 'Product 10')], 'Задача 1: ответы не совпадают'
print('Задача 1: OK')

sales_data = Extraction.from_csv('sales_data.csv')
filtered_sales1 = Transformation.filter_by_date(sales_data, '2023-01-01', '2023-06-30')
assert rows(filtered_sales1[5:105:36]) == [('10', '2023-02-04', 530.21, 'Product 1'),
                                           ('97', '2023-03-16', 518.75, 'Product 8'),
                                           ('163', '2023-06-12', 706.27, 'Product 9')], 'Задача 2: даты не совпадают'
filtered_sales2 = Transformation.filter_by_amount(filtered_sales1, 100, 1000)
assert rows(filtered_sales2[5:105:36]) == [('11', '2023-01-04', 974.04, 'Product 10'),
                                           ('104', '2023-06-19', 680.99, 'Product 9'),
                                           ('178', '2023-01-28', 417.43, 'Product 7')], 'Задача 2: суммы не совпадают'
print('Задача 2: OK')

assert round(Analysis.calculate_total_sales(sales_data), 2) == 522581.97, 'Задача 3: общая сумма не совпадает'
assert round(Analysis.calculate_average_sales(sales_data), 2) == 522.58, 'Задача 3: средняя сумма не совпадает'
print('Задача 3: OK')

Loading.to_csv(filtered_sales2, 'filtered_sales.csv')
assert read_csv('filtered_sales.csv') == read_csv('filtered_sales_cor.csv'), 'Задача 4: файлы не совпадают'
print('Задача 4: OK')

print('Поздравляем, все проверки пройдены!')
