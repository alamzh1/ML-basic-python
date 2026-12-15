"""Локальная проверка: сравнивает результат по аптеке А123 с «Пример результата.xlsx» по № п/п."""
import datetime
import os

import pandas as pd

import solution

solution.main()
day = datetime.date.today().strftime('%d.%m.%Y')
result = pd.read_excel(os.path.join(solution.RESULT_DIR, day, 'А123 - результат.xlsx'), dtype=str)
example = pd.read_excel(os.path.join(solution.BASE, 'Пример результата.xlsx'), dtype=str)

assert list(result.columns) == solution.RESULT_COLUMNS, 'Неверный состав или порядок столбцов'
merged = result.merge(example, on='№ п/п', suffixes=('', '_ex'))
assert len(merged) == len(example), 'Не все строки примера нашлись в результате'

failed = 0
for col in solution.RESULT_COLUMNS[1:]:
    diff = (merged[col].fillna('') != merged[col + '_ex'].fillna('')).sum()
    failed += diff
    print(f"{'OK ' if not diff else 'ERR'} {col:35} расхождений: {diff}")

assert not failed, f'Не совпало ячеек: {failed}'
print('Поздравляем, все проверки пройдены!')
