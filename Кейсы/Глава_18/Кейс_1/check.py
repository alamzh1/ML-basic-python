"""Локальная проверка: эталоны курса для трех задач и случаи, описанные в условии, но не покрытые эталонами."""
import os
import tempfile

import etalon
from solution import MALICIOUS_HEADER, check_for_malicious_code, check_user_module, run_tests


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def always_three(a, b):
    return 3


if __name__ == '__main__':
    for module_name, result_file, reference in (('user', 'output.txt', 'res_cor.txt'),
                                                ('user_malicious', 'output2.txt', 'cor_output_2.txt'),
                                                ('user_inf', 'output3.txt', 'cor_res_3.txt')):
        check_user_module(module_name, result_file)
        assert read(result_file) == read(reference), f'{module_name}: ответы не совпадают'
        print(f'{module_name}: OK')

    with tempfile.TemporaryDirectory() as folder:
        report = os.path.join(folder, 'report.txt')

        # Все тесты пройдены
        run_tests(etalon.add, etalon.add, [(1, 2), (3, 4)], report)
        assert read(report) == 'Тест пройден\nТест пройден\n'

        # Ошибка в коде пользователя останавливает проверку, пройденные тесты остаются в отчете
        run_tests(always_three, etalon.add, [(1, 2), (1, 'x'), (1, 2)], report)
        report_text = read(report)
        assert report_text.startswith('Тест пройден\nОшибка при выполнении кода пользователя: ')
        assert report_text.count('Тест') == 1
        print('run_tests: OK')

        # Проверка на вредоносный код
        cases = {
            'def f(:\n    pass': 'Код содержит синтаксическую ошибку: SyntaxError',
            'def f():\n  pass\n pass': 'Код содержит синтаксическую ошибку: IndentationError',
            'obj.exec()': 'Код содержит запрещенный атрибут: exec',
            'x = obj.eval': 'Код содержит запрещенный атрибут: eval',
            'eval("1")': 'Код содержит вызов eval()',
            'exec("1")': 'Код содержит вызов exec()',
        }
        for code, message in cases.items():
            assert check_for_malicious_code(code, report) == message, code
            assert read(report) == MALICIOUS_HEADER + message, code
        assert check_for_malicious_code('def f(a, b):\n    return a + b', report) is None
        print('check_for_malicious_code: OK')

    print('Поздравляем, все проверки пройдены!')
