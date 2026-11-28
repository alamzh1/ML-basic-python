import os
import re

import pandas as pd

# Шаблон имени чека: 2023-02-15-10-26-0.csv  (ГГГГ-ММ-ДД-ЧЧ-ММ-N.csv)
FILE_PATTERN = re.compile(r'^\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d+\.csv$')
COLUMNS = ['date', 'product', 'store', 'cost']


def process_files(src_folder, dest_folder):
    frames = []
    for name in sorted(os.listdir(src_folder)): #имена всех файлов папки, отсортированные по алфавиту (чтобы объединение было детерминированным)
        if not FILE_PATTERN.match(name):
            continue
        df = pd.read_csv(os.path.join(src_folder, name), sep=';') 
        frames.append(df[COLUMNS])  # лишние столбцы (например, id) отбрасываем

    result = pd.concat(frames, ignore_index=True)
    # дата в ISO-формате (в данных есть "2023-02-30"), поэтому строковая сортировка корректна
    result = result.sort_values(['date', 'product'], kind='stable').reset_index(drop=True)

    os.makedirs(dest_folder, exist_ok=True)
    result.to_csv(os.path.join(dest_folder, 'combined_data.csv'), sep=',', index=False)



# ## 1 кейс

# **Ваша задача написать функцию `process_files`, которая принимает на вход два пути к папкам. Из первой папки необходимо выбрать все "чеки" (файлы по шаблону из условия), а во вторую папку сохранить один объединенный чек (отсортированный по дате, а затем по продукту) под названием `combined_data.csv`.**

# **Важно**

# Перед началом решения выполните следующую ячейку, чтобы загрузить папку с файлами. После выполнения, в папке `reports_main` будут храниться все присланные магазинами чеки.

# !wget https://github.com/vs8th/reports/archive/main.zip

# import zipfile

# with zipfile.ZipFile("main.zip", 'r') as zip_ref:
#     zip_ref.extractall("/content")

# !rm main.zip

# Чтобы посмотреть как выглядят подходящие для объединения чеки выполните следующую ячейку.

# import pandas as pd

# df = pd.read_csv('reports-main/2023-02-17-05-38-2.csv', sep=";")
# df

# **Решение**

# Напишите свое решение ниже

# **Примечание**

# Не все файлы подходящие по названию, будут подходить по содержанию. Там может оказаться лишний столбец, например. Ориентируйтесь на столбцы из чека выше - это то, что вас интересует. Остальные столбцы можно просто отбросить.

# **Важно**: разделителем файла на выходе должна быть запятая.

# def process_files(src_folder, dest_folder):

  


# src_folder = 'reports-main'
# dest_folder = 'comb_reports'
# process_files(src_folder, dest_folder)

# ✏️ ✏️ ✏️

# **Проверка**

# Чтобы проверить свое решение, запустите код в следующих ячейках

# # Здесь будет скачиваться файл с эталонным ответом

# !wget https://gist.github.com/Vs8th/9347dd7b8f59de2997feb19770dc32c1/raw/data.csv

# import pandas as pd

# user_answer = pd.read_csv(f'{dest_folder}/combined_data.csv')
# correct_answer = pd.read_csv('data.csv')

# try:
#   assert (user_answer == correct_answer).all().all(), 'Ответы не совпадают'
#   assert user_answer.columns.equals(correct_answer.columns), 'Названия столбцов не совпадают'
# except Exception as err:
#   raise AssertionError(f'При проверке возникла ошибка {repr(err)}')
# else:
#   print('Поздравляем, Вы справились и успешно прошли все проверки!')