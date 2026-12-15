"""Сверка реализации аптек с выгрузкой из СБИС перед загрузкой в 1С."""
import datetime
import os

import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
INCOMING_DIR = BASE                      # файлы «Входящие NN.csv» лежат в корне кейса
PHARMACY_DIR = os.path.join(BASE, 'csv', 'correct')
RESULT_DIR = os.path.join(BASE, 'Результат')
ENCODING = 'cp1251'

SBIS_COLUMNS = [
    "Дата", "Номер", "Сумма", "Статус", "Примечание", "Комментарий",
    "Контрагент", "ИНН/КПП", "Организация", "ИНН/КПП", "Тип документа",
    "Имя файла", "Дата", "Номер 1", "Сумма 1", "Сумма НДС", "Ответственный",
    "Подразделение", "Код", "Дата", "Время", "Тип пакета",
    "Идентификатор пакета", "Запущено в обработку", "Получено контрагентом",
    "Завершено", "Увеличение суммы", "НДC", "Уменьшение суммы", "НДС",
]
DOC_TYPES = ["СчФктр", "УпдДоп", "УпдСчфДоп", "ЭДОНакл"]
RESULT_COLUMNS = [
    '№ п/п', 'Штрих-код партии', 'Наименование товара', 'Поставщик',
    'Дата приходного документа', 'Номер приходного документа',
    'Дата накладной', 'Номер накладной', 'Номер счет-фактуры',
    'Сумма счет-фактуры', 'Кол-во',
    'Сумма в закупочных ценах без НДС', 'Ставка НДС поставщика',
    'Сумма НДС', 'Сумма в закупочных ценах с НДС', 'Дата счет-фактуры', 'Сравнение дат',
]
MISMATCH = 'Не совпадает!'


def csv_files(folder, prefix=''):
    """CSV-файлы папки в алфавитном порядке; файлы с другим расширением пропускаются."""
    return [os.path.join(folder, name) for name in sorted(os.listdir(folder))
            if name.startswith(prefix) and name.lower().endswith('.csv')]


def load_sbis(folder=INCOMING_DIR):
    """Все выгрузки СБИС в одном датафрейме.

    Каждый файл читается со своей строкой заголовка (header=0), поэтому заголовки
    не попадают в данные. Столбцы нумеруются, а после склейки получают имена из
    задания: так повторяющиеся названия («Дата», «ИНН/КПП») не мешают concat.
    """
    frames = []
    for path in csv_files(folder, prefix='Входящие'):
        df = pd.read_csv(path, sep=';', encoding=ENCODING, dtype=str)
        df.columns = range(df.shape[1])
        frames.append(df)
    sbis = pd.concat(frames, ignore_index=True)
    sbis.columns = [name.replace(' ', '_') for name in SBIS_COLUMNS]
    return sbis


def to_full_date(value):
    """'30.09.21' -> '30.09.2021'; пустое значение -> ''."""
    if pd.isna(value) or str(value).strip() == '':
        return ''
    return datetime.datetime.strptime(value.strip(), '%d.%m.%y').strftime('%d.%m.%Y')


def build_index(sbis):
    """Номер документа -> (номер, сумма, дата) первого подходящего документа.

    Порядок строк выгрузки сохраняется, поэтому при нескольких подходящих
    документах остаётся первый, как требует задание.
    """
    # Поиск идёт по первому «Номер». Дата берётся вторая (столбец 12): это дата
    # самого счёт-фактуры, а первая «Дата» означает поступление документа в СБИС.
    docs = sbis.iloc[:, [12, 1, 2, 10]]
    docs.columns = ['date', 'number', 'amount', 'doc_type']
    docs = docs[docs['doc_type'].isin(DOC_TYPES)].drop_duplicates('number', keep='first')
    return {row.number: (row.number, row.amount, to_full_date(row.date))
            for row in docs.itertuples(index=False)}


def process_pharmacy(path, index):
    df = pd.read_csv(path, sep=';', encoding=ENCODING,
                     dtype={'Номер накладной': str, 'Дата накладной': str})

    numbers, amounts, dates, compare = [], [], [], []
    for supplier, number, invoice_date in zip(df['Поставщик'], df['Номер накладной'],
                                              df['Дата накладной']):
        if isinstance(supplier, str) and 'ЕАПТЕКА' in supplier.upper():
            number = f'{number}/15'
        found_number, found_amount, found_date = index.get(number, ('', '', ''))

        invoice_date = '' if pd.isna(invoice_date) else invoice_date.strip()
        numbers.append(found_number)
        amounts.append(found_amount)
        dates.append(found_date)
        # пустая дата счёт-фактуры при заполненной дате накладной тоже расхождение
        compare.append(MISMATCH if found_date != invoice_date else '')

    df['Номер счет-фактуры'] = numbers
    df['Сумма счет-фактуры'] = amounts
    df['Дата счет-фактуры'] = dates
    df['Сравнение дат'] = compare
    return df[RESULT_COLUMNS]


def main():
    index = build_index(load_sbis())

    out_dir = os.path.join(RESULT_DIR, datetime.date.today().strftime('%d.%m.%Y'))
    os.makedirs(out_dir, exist_ok=True)       # создаёт и «Результат», и папку с датой

    for path in csv_files(PHARMACY_DIR):
        result = process_pharmacy(path, index)
        name = os.path.splitext(os.path.basename(path))[0]
        out_path = os.path.join(out_dir, f'{name} - результат.xlsx')
        result.to_excel(out_path, index=False)
        found = (result['Номер счет-фактуры'] != '').sum()
        mismatches = (result['Сравнение дат'] == MISMATCH).sum()
        print(f'{name}: строк {len(result)}, найдено {found}, расхождений дат {mismatches} -> {out_path}')


if __name__ == '__main__':
    main()
